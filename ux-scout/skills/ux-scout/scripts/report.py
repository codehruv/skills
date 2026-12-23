#!/usr/bin/env python3
"""Turn findings.json and its screenshots into one illustrated page, report.html.

Usage: report.py RUN_FOLDER
"""
import base64
import json
import sys
from html import escape
from pathlib import Path

STYLE = """
:root { color-scheme: light dark; --ink: light-dark(#1c2126, #e9ecef); --soft: light-dark(#5b6670, #a3adb6);
  --page: light-dark(#fbfaf7, #14171a); --card: light-dark(#fff, #1d2125); --line: light-dark(#dfe2e4, #343a40);
  --borrow: light-dark(#1d6b45, #7bd1a5); --fix: light-dark(#a3401c, #f2a27f); }
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--ink); font: 16px/1.55 system-ui, sans-serif; }
main { max-width: 1080px; margin: 0 auto; padding: 48px 20px 80px; }
h1 { font-size: 2rem; line-height: 1.2; margin: 0 0 8px; }
h2 { font-size: 1.3rem; margin: 56px 0 16px; }
h3 { font-size: 1.05rem; margin: 0 0 10px; }
.soft { color: var(--soft); }
article { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 20px; margin: 0 0 20px; }
.shots { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); gap: 12px; margin-bottom: 16px; }
.shots figure { margin: 0; }
.shots img { display: block; width: 100%; max-height: 420px; object-fit: contain; object-position: top; border: 1px solid var(--line); border-radius: 8px; }
figcaption, .fault { color: var(--soft); font-size: .85rem; }
p { margin: 0 0 8px; max-width: 72ch; }
.kind { font-weight: 650; }
.kind.borrow { color: var(--borrow); }
.kind.fix { color: var(--fix); }
.lesson { font-weight: 600; }
a { color: inherit; }
"""
TEXT = ("id", "journey", "screen", "saw", "effect", "lesson")
LABEL = {"borrow": "Borrow", "fix": "Fix"}


def check(run, data):
    """Return the problems that would make the report untrustworthy."""
    problems, seen = [], set()
    for key in ("site", "date", "permission", "findings"):
        if not data.get(key):
            problems.append(f"findings.json has no {key}")
    for number, item in enumerate(data.get("findings", []), 1):
        name = item.get("id") or f"finding {number}"
        problems += [f"{name}: {key} is missing" for key in TEXT if not str(item.get(key, "")).strip()]
        if name in seen:
            problems.append(f"{name}: this id is used twice")
        seen.add(name)
        if item.get("kind") not in LABEL:
            problems.append(f"{name}: kind must be borrow or fix")
        if not item.get("shots"):
            problems.append(f"{name}: no screenshot")
        for shot in item.get("shots", []):
            path = (run / shot).resolve()
            if not path.is_relative_to(run) or not path.is_file():
                problems.append(f"{name}: {shot} isn't in the run folder")
        fault = item.get("fault")
        if fault and not (fault.get("hits") or (fault.get("kind") == "offline" and fault.get("offline"))):
            problems.append(f"{name}: nothing shows that the {fault.get('kind', '')} fault happened")
    problems += [f"top: {i} isn't a finding" for i in data.get("top", []) if i not in seen]
    return problems


def picture(run, shot, screen):
    kind = "jpeg" if shot.lower().endswith((".jpg", ".jpeg")) else "webp" if shot.lower().endswith(".webp") else "png"
    source = f"data:image/{kind};base64," + base64.b64encode((run / shot).read_bytes()).decode()
    name = escape(Path(shot).stem.replace("-", " "))
    return f'<figure><img src="{source}" alt="{escape(screen)}: {name}"><figcaption>{name}</figcaption></figure>'


def card(run, item):
    fault = item.get("fault")
    note = ""
    if fault:
        proof = f"{fault['hits']} request(s) affected" if fault.get("hits") else "browser confirmed offline"
        back = f" Recovery: {fault['recovered']}" if fault.get("recovered") else ""
        note = f'<p class="fault">Simulated fault: {escape(str(fault["kind"]))}, {proof}.{escape(back)}</p>'
    kind = item["kind"]
    return (
        f'<article id="{escape(item["id"])}"><h3><span class="kind {kind}">{LABEL[kind]}</span> · {escape(item["screen"])} '
        f'<span class="soft">{escape(item["id"])}</span></h3>'
        f'<div class="shots">{"".join(picture(run, s, item["screen"]) for s in item["shots"])}</div>'
        f'<p>{escape(item["saw"])}</p><p class="soft">{escape(item["effect"])}</p>'
        f'<p class="lesson">{escape(item["lesson"])}</p>{note}</article>'
    )


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    run = Path(sys.argv[1]).resolve()
    data = json.loads((run / "findings.json").read_text(encoding="utf-8"))
    problems = check(run, data)
    if problems:
        sys.exit("The report wasn't built:\n- " + "\n- ".join(problems))
    findings = data["findings"]
    by_id = {item["id"]: item for item in findings}
    top = "".join(f'<li><a href="#{escape(i)}">{escape(by_id[i]["lesson"])}</a></li>' for i in data.get("top", []))
    body = f"<h2>Start here</h2><ol>{top}</ol>" if top else ""
    walked = [item for item in findings if not item.get("fault")]
    for journey in dict.fromkeys(item["journey"] for item in walked):
        body += f"<h2>{escape(journey)}</h2>" + "".join(card(run, i) for i in walked if i["journey"] == journey)
    provoked = [item for item in findings if item.get("fault")]
    if provoked:
        body += "<h2>When things go wrong</h2>" + "".join(card(run, i) for i in provoked)
    gaps = "".join(f"<li>{escape(gap)}</li>" for gap in data.get("not_covered", [])) or "<li>Nothing noted</li>"
    facts = [data["date"], data.get("visitor"), f"Permission: {data['permission']}"]
    facts += [f"{data['actions']} actions"] if data.get("actions") else []
    facts += [f"{data['blocked_writes']} writes blocked"] if data.get("blocked_writes") is not None else []
    title = f"UX scout: {escape(data['site'])}"
    page = (
        f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        f"<title>{title}</title><style>{STYLE}</style><main><h1>{title}</h1>"
        f'<p class="soft">{escape(" · ".join(str(f) for f in facts if f))}</p>{body}<h2>Not covered</h2><ul>{gaps}</ul></main></html>'
    )
    (run / "report.html").write_text(page, encoding="utf-8")
    print(run / "report.html")


if __name__ == "__main__":
    main()
