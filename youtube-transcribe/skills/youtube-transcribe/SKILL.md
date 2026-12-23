---
name: youtube-transcribe
description: Turn a .vtt or .srt caption file, text from YouTube's transcript panel, or your own recording into clean Markdown with timestamps that link back to the moment in the video. Use when someone wants a transcript, captions cleaned up, quotes with times, or notes and summaries that need the video's actual words, even if they only paste a YouTube link and ask what it says. Doesn't download from YouTube. Checks creators' rights before republishing.
---

# YouTube transcribe

Produce a transcript someone can read, search and check against the video. Every paragraph links to its moment.

## 1. Choose the source

Use the first one that's available:

1. **A caption file the user has.** Video owners can download captions from YouTube Studio. This is the most reliable route.
2. **Text they paste from the video page.** On YouTube, "Show transcript" is under the video's description. Save each entry as one line, `**2:05** the words`, below a heading and a `- Video:` line with the full `watch?v=` address. That file is your `talk.raw.md`, so skip to step 3.
3. **A recording they own or may transcribe**, using speech recognition on this machine.

If they only give you a link, say you don't fetch from YouTube, because its terms restrict automated access and downloads. Then explain routes 1 and 2. Don't use another tool to download the video, its audio or its captions, and don't work around paywalls, DRM or private videos.

## 2. Run the script

It needs [uv](https://docs.astral.sh/uv/).

```sh
uv run scripts/transcribe.py captions.vtt --title "My talk" --url "https://youtu.be/VIDEO_ID" --raw -o talk.raw.md
uv run --with faster-whisper --with "av<17" scripts/transcribe.py recording.mp3 --title "My talk" --raw -o talk.raw.md
```

| Option | Use |
|---|---|
| `--lang hi` | Language of a recording. The default is `en`, and `auto` detects it |
| `--raw` | One line per caption with its exact time, ready to edit |
| `--every 60` | Without `--raw`: finished, unedited paragraphs of about this many seconds, already linked |
| `--model medium` | Better recognition for recordings, but slower. The default is `small` |
| `--force` | Replace an existing file |

YouTube's automatic caption files repeat each line as it scrolls. The script removes those repeats, so use it instead of cleaning the file by hand. A long recording can take many minutes, so run it in the background.

For several files, go one at a time and skip any already done.

## 3. Make it readable, and prove you kept the words

Automatic captions arrive in fragments with no punctuation. Unless they want the raw text, write `talk.md` from `talk.raw.md`: join the lines into paragraphs, then add punctuation, capitals and a few headings.

Start each paragraph with the time of its first caption, as `**02:05**`. Break wherever the topic turns or a quotable line begins, so its time is exact. Don't tidy the speaker's grammar or drop repeats. Then run:

```sh
uv run scripts/transcribe.py talk.raw.md --finish talk.md
```

It lists every word you changed, with its time, and turns the times into links. Undo changes you didn't mean, because small rewrites are easy to make and hard to see. Then run it again.

If a word looks misheard, keep it and put your reading beside it: `cooper netties [Kubernetes?]`. Mark a passage nobody could follow as `[unclear]`. The comparison ignores brackets.

Then check the whole:

- Compare the last timestamp with the video's length. A large gap means missing text.
- List doubtful names, numbers and technical terms with their timestamps, so the user can listen to those moments only.
- If you have no source text, say so. Never fill in a transcript or a quote from memory or from the title.

## 4. Deliver it

Keep the script's format:

```markdown
# Video title

- Channel: Creator's name
- Video: https://www.youtube.com/watch?v=VIDEO_ID
- Text from: automatic captions (en). Not checked against the audio.

## A heading you added

**[02:05](https://www.youtube.com/watch?v=VIDEO_ID&t=125s)** Text from this moment...
```

Say in one line what you changed, such as "Punctuation and headings added. No words changed."

If they asked for a summary or quotes, build it from this file and give a timestamp for each claim. Copy quotes exactly, take each time from the raw file, and mark any correction in [brackets].

## Respect the creator

The words belong to whoever made the video, and a transcript is a copy of their work.

- Personal notes, accessibility and short credited quotes are common uses, but the law varies by country. Don't promise that something is fair use.
- Before publishing a full transcript or a translation, or using transcripts as training data, ask whether they have permission or a license that allows it. A Creative Commons license still needs credit.
- Offer an alternative that sends people to the creator: a summary in the user's own words, a few short quotes and a link.
- Take care with private people, children and sensitive disclosures, even in a public video.
