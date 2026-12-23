#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Turn a caption file or your own recording into timestamped Markdown. Fetches nothing from YouTube.

  uv run transcribe.py captions.vtt --title "My talk" --url https://youtu.be/VIDEO_ID
  uv run --with faster-whisper --with "av<17" transcribe.py recording.mp3 --title "My talk"
  uv run transcribe.py talk.raw.md --finish talk.md   list changed words in an edited copy, then link its times
"""
import argparse
import difflib
import html
import re
import sys
import urllib.parse
from pathlib import Path

TIME = r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{3})"


def video_id(s):
    if re.fullmatch(r"[\w-]{11}", s) and not Path(s).exists():
        return s
    u = urllib.parse.urlparse(s)
    host = (u.hostname or "").removeprefix("www.").removeprefix("m.")
    if host == "youtu.be":
        v = u.path.strip("/").split("/")[0]
    elif host in ("youtube.com", "music.youtube.com", "youtube-nocookie.com"):
        m = re.match(r"/(?:shorts|live|embed)/([\w-]{11})", u.path)
        v = m[1] if m else urllib.parse.parse_qs(u.query).get("v", [""])[0]
    else:
        return None
    return v if re.fullmatch(r"[\w-]{11}", v) else None


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def parse_captions(text):
    """VTT or SRT. YouTube's automatic captions repeat each line two or three times as it scrolls, so drop the repeats."""
    cues, shown = [], []
    for block in re.split(r"\n{2,}", text.replace("\r\n", "\n").lstrip("﻿")):
        lines = block.split("\n")
        at = next((i for i, l in enumerate(lines) if re.match(rf"\s*{TIME}\s*-->", l)), None)
        if at is None:
            continue
        times = [int(h or 0) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000 for h, m, s, ms in re.findall(TIME, lines[at])]
        now = [c for c in map(clean, lines[at + 1:]) if c]
        # Only a cue that touches the previous one can be scrolling. A later repeat is real speech.
        touching = cues and times[0] - cues[-1][1] < 0.05
        keep = 0
        if touching:
            keep = next((n for n in range(min(len(shown), len(now)), 0, -1) if shown[-n:] == now[:n]), 0)
        new = " ".join(now[keep:])
        if new:
            cues.append([times[0], times[1], new])
        elif cues:
            cues[-1][1] = times[1]
        if now:
            shown = now
    return [(a, t) for a, _, t in cues]


def transcribe_audio(path, model, lang):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Local audio needs faster-whisper. Run: uv run --with faster-whisper --with \"av<17\" transcribe.py ...")
    segments, info = WhisperModel(model, device="auto", compute_type="auto").transcribe(str(path), language=lang)
    out = [(s.start, clean(s.text)) for s in segments if clean(s.text)]
    return out, f"speech recognition, faster-whisper {model} ({info.language}), {stamp(info.duration)} long"


def group(cues, every):
    """Join captions into paragraphs of about `every` seconds, ending on a sentence when there is one."""
    out, start, words = [], None, []
    if sum(text[-1] in ".?!…。" for _, text in cues) < len(cues) / 20:  # unpunctuated captions have no sentence to wait for
        for t, text in cues:
            if start is not None and t - start >= every:
                out.append((start, " ".join(words)))
                start, words = None, []
            start = t if start is None else start
            words.append(text)
        return out + ([(start, " ".join(words))] if words else [])
    for t, text in cues:
        if start is not None and t - start >= every and (words[-1][-1] in ".?!…。" or t - start >= every * 1.5):
            out.append((start, " ".join(words)))
            start, words = None, []
        start = t if start is None else start
        words.append(text)
    if words:
        out.append((start, " ".join(words)))
    return out


def stamp(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02}:{t % 60:02}" if t >= 3600 else f"{t // 60:02}:{t % 60:02}"


def spoken(md):
    """[(word, timestamp)] from a transcript, ignoring headings, details, punctuation, case and [notes]."""
    out, now = [], "start"
    for line in md.splitlines():
        if re.match(r"\s*(#|>|---|- (Channel|Video|Text from):)", line):
            continue
        line = re.sub(r"\]\([^)]*\)", "]", line)
        for part in re.split(r"(\*\*\[?[\d:]+\]?\*\*)", line):
            if m := re.fullmatch(r"\*\*\[?([\d:]+)\]?\*\*", part):
                now = stamp(sum(int(x) * 60**n for n, x in enumerate(reversed(m[1].split(":")))))
            else:
                text = re.sub(r"\[[^\]]*\]", " ", part).lower().replace("’", "'")
                out += [(w, now) for w in re.findall(r"\w+(?:'\w+)*", text)]
    timed = [x for x in out if x[1] != "start"]
    return timed or out  # anything above the first timestamp is an introduction, not speech


def finish(raw, path):
    """List every wording change, then turn plain timestamps into links to the video."""
    edited = path.read_text(encoding="utf-8")
    a, b = spoken(raw), spoken(edited)
    diffs = [d for d in difflib.SequenceMatcher(None, [w for w, _ in a], [w for w, _ in b], autojunk=False).get_opcodes() if d[0] != "equal"]
    for _, i, j, k, l in diffs:
        at = a[min(i, len(a) - 1)][1] if a else "start"
        print(f"{at}  was: {' '.join(w for w, _ in a[i:j]) or '(nothing)'}  now: {' '.join(w for w, _ in b[k:l]) or '(removed)'}")
    wrong = sorted({t for _, t in b} - {t for _, t in a} - {"start"})
    if wrong:
        print(f"Times that are not in the source: {', '.join(wrong)}")
    if m := re.search(r"watch\?v=([\w-]{11})", raw):
        def link(t):
            secs = sum(int(x) * 60**n for n, x in enumerate(reversed(t[1].split(":"))))
            return f"**[{t[1]}](https://www.youtube.com/watch?v={m[1]}&t={secs}s)**"
        edited, n = re.subn(r"\*\*\[?(\d+(?::\d{2}){1,2})\]?\*\*", link, edited)
        if n:
            path.write_text(edited, encoding="utf-8")
            print(f"Linked {n} timestamps.")
    print(f"{len(diffs)} wording changes." if diffs else f"Same {len(a)} words.")
    return bool(diffs or wrong)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", help=".vtt/.srt file, or a recording you may transcribe")
    p.add_argument("-o", "--out", type=Path, help="Markdown file to write (default: print)")
    p.add_argument("--title")
    p.add_argument("--channel")
    p.add_argument("--url", help="Video URL, so timestamps link to it")
    p.add_argument("--lang", default="en", help="Language of a recording, e.g. hi (default en), or auto to detect it")
    p.add_argument("--every", type=int, default=30, help="Seconds per paragraph (default 30)")
    p.add_argument("--model", default="small", help="faster-whisper model for recordings (default small)")
    p.add_argument("--raw", action="store_true", help="One line per caption with its exact time, ready to edit")
    p.add_argument("--finish", type=Path, metavar="EDITED", help="Compare an edited copy with this raw transcript, then link its timestamps")
    p.add_argument("--force", action="store_true", help="Replace an existing output file")
    a = p.parse_args()
    if a.out and a.out.exists() and not a.force:
        sys.exit(f"{a.out} already exists. Use --force to replace it.")

    if a.finish:
        sys.exit(finish(Path(a.source).read_text(encoding="utf-8"), a.finish))

    path = Path(a.source)
    vid = video_id(a.url or a.source)
    if path.is_file():
        if path.suffix.lower() in (".vtt", ".srt"):
            text = path.read_text(encoding="utf-8")
            auto = re.search(r"<\d\d:\d\d:\d\d\.\d{3}><c>", text)  # word-by-word times only appear in automatic captions
            cues, how = parse_captions(text), f"{'automatic captions' if auto else 'captions'} in {path.name}"
        else:
            cues, how = transcribe_audio(path, a.model, a.lang if a.lang != "auto" else None)
    elif vid:
        sys.exit("This script doesn't fetch from YouTube. Give it a caption file, or save the text from the video page's\n"
                 "Show transcript panel. Nothing was written.")
    else:
        sys.exit(f"{a.source} is not a file.")
    if not cues:
        sys.exit("No speech found. Nothing was written.")

    title, channel = a.title or path.stem, a.channel
    md = [f"# {title}", ""]
    if channel:
        md.append(f"- Channel: {channel}")
    if vid:
        md.append(f"- Video: https://www.youtube.com/watch?v={vid}")
    md += [f"- Text from: {how}. Not checked against the audio.", ""]
    if a.raw:
        md += [f"**{stamp(t)}** {text}" for t, text in cues] + [""]
    for t, text in [] if a.raw else group(cues, a.every):
        link = f"[{stamp(t)}](https://www.youtube.com/watch?v={vid}&t={int(t)}s)" if vid else stamp(t)
        md += [f"**{link}** {text}", ""]
    text = "\n".join(md)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf-8")
        print(f"Wrote {a.out}: {len(cues)} captions, last one starts at {stamp(cues[-1][0])}. {how}.")
    else:
        print(text)


if __name__ == "__main__":
    main()
