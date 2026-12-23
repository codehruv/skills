#!/usr/bin/env python3
"""Check a C4 model in Markdown and name the one section to work on next. Standard library only, no network.

  check.py architecture.md
  check.py architecture.md --openapi openapi.json     compare the arrows with the contract too
  check.py architecture.md --all                      every finding, not only the next section
  check.py architecture.md --mermaid                  print diagrams drawn from the tables

Exit 0: every section passes. 1: something to write or fix.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SECTIONS = [("System context", True), ("Containers", True), ("Components", False), ("Contracts", False), ("Dynamic", False),
            ("Deployment", False), ("Open questions", True)]
# Relationships that cross a process and need a written contract. Database protocols are left to the schema.
REMOTE = r"\b(https?|rest|graphql|grpc|rpc|soap|websockets?|webhooks?|amqp|kafka|nats|mqtt|sqs|sns|pub/?sub|queue|events?)\b"
METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def sections(md):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    parts = re.split(r"^##[ \t]+(.+?)[ \t]*$", md, flags=re.M)
    return {h.lower(): b.strip() for h, b in zip(parts[1::2], parts[2::2])}


def tables(body):
    """Each table as a list of {lowercase header: cell}."""
    out, head = [], None
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            head = None
            continue
        cells = [c.strip().strip("*`") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if head is None:
            head = [c.lower() for c in cells]
            out.append([])
        elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
            out[-1].append(dict(zip(head, cells)))
    return [t for t in out if t]


def check_questions(body):
    if re.fullmatch(r"none\.?", body, re.I) or not body:
        return []
    return [f'"{q}": add an `Owner:` or `Conclusion:` line'
            for q, b in re.findall(r"^###\s+(.+)\n((?:(?!^###).*\n?)*)", body, re.M)
            if not re.search(r"^\W*(owner|conclusion)\b.*:\W*\S", b, re.I | re.M)]


def check_views(name, body, doc):
    if re.fullmatch(r"none\.?.*", body, re.I | re.S) and name not in ("System context", "Containers"):
        return []
    known, out = {}, []
    for sec in ("system context", "containers", "components"):
        for t in tables(doc.get(sec, "")):
            known.update({r["element"].lower(): r for r in t if r.get("element")})
        if sec == name.lower():
            break
    here = tables(body)
    els = [r for t in here for r in t if "element" in r]
    rels = [r for t in here for r in t if "from" in r and "to" in r]
    if name in ("System context", "Containers", "Components") and not els:
        out.append("needs an `Element | ...` table")
    if name in ("System context", "Containers") and not rels:
        out.append("needs a `From | To | Description` table")
    if not re.search(r"^\W*key\W*:", body, re.I | re.M):
        out.append("needs a `Key:` line explaining the notation")
    for r in els:
        e = r["element"]
        if name == "System context":
            if r.get("type", "").lower() not in ("person", "software system"):
                out.append(f'{e}: Type must be Person or Software system, not "{r.get("type", "")}"')
        elif not r.get("technology"):
            out.append(f"{e}: name its technology, or write TBD and add an open question")
        if not (r.get("description") or r.get("responsibility")):
            out.append(f"{e}: say what it does")
    used = {r[k].lower() for r in rels for k in ("from", "to")}
    for r in rels:
        edge = f"{r['from']} -> {r['to']}"
        out += [f"{edge}: {r[k]} is not declared in this view or a higher one" for k in ("from", "to") if r[k].lower() not in known]
        if len(r.get("description", "").split()) < 2:
            out.append(f'{edge}: describe the intent; "{r.get("description", "")}" is too thin')
        if name == "Containers" and not r.get("technology"):
            out.append(f"{edge}: name the protocol, n/a for a person, or TBD")
    if name in ("System context", "Containers"):
        out += [f"{r['element']}: nothing connects to it" for r in els if rels and r["element"].lower() not in used]
    if name == "System context":
        tech = {r["technology"].lower() for t in tables(doc.get("containers", "")) for r in t if "element" in r and r.get("technology")}
        out += [f'mentions "{t}"; keep technology for Containers' for t in sorted(tech - {"tbd", "n/a"})
                if re.search(rf"(?<!\w){re.escape(t)}(?!\w)", body, re.I)]
    return out


def rows(doc, section, *cols):
    return [r for t in tables(doc.get(section, "")) for r in t if all(c in r for c in cols)]


def circles(edges):
    left = {}
    for a, b in edges:
        left.setdefault(a, set()).add(b)
        left.setdefault(b, set())
    while ready := [n for n, out in left.items() if not out & set(left)]:
        for n in ready:
            del left[n]
    return sorted(left)


def check_components(doc):
    names = {r["element"].lower() for r in rows(doc, "components", "element")}
    edges = [(r["from"].lower(), r["to"].lower()) for r in rows(doc, "components", "from", "to")]
    loop = circles([(a, b) for a, b in edges if a in names and b in names])
    return [f"these components depend on each other in a circle: {', '.join(loop)}"] if loop else []


def operations(files):
    """operationId -> (file, security declared, has an error response)"""
    out, problems = {}, []
    for f in files:
        api = json.loads(f.read_text(encoding="utf-8"))
        for path, item in api.get("paths", {}).items():
            for method, op in item.items():
                if method not in METHODS:
                    continue
                oid = op.get("operationId")
                if not oid:
                    problems.append(f"{f.name}: {method.upper()} {path} has no operationId")
                    continue
                if "security" not in op and "security" not in api:
                    problems.append(f"{f.name}#{oid}: declare its security, or [] if it is public")
                if not any(str(c).startswith(("4", "5")) or c == "default" for c in op.get("responses", {})):
                    problems.append(f"{f.name}#{oid}: describe at least one error response")
                bodies = {"response": m for c, r in op.get("responses", {}).items() if str(c).startswith("2") for m in r.get("content", {}).values()}
                bodies |= {"request": m for m in op.get("requestBody", {}).get("content", {}).values()}
                out[f"{f.name}#{oid}"] = f"{method.upper()} {path}"
                for kind, media in bodies.items():
                    if not set(media.get("schema", {})) - {"type", "title", "description"}:
                        problems.append(f"{f.name}#{oid}: the {kind} doesn't say which fields it has")
                if method in ("post", "put", "patch") and "requestBody" not in op:
                    problems.append(f"{f.name}#{oid}: has no request body; confirm it needs no input")
    return out, problems


def check_contracts(doc, files):
    people = {r["element"].lower() for r in rows(doc, "system context", "element") if r.get("type", "").lower() == "person"}
    arrows = {(r["from"].lower(), r["to"].lower()): r for sec in ("containers", "components") for r in rows(doc, sec, "from", "to")}
    have = rows(doc, "contracts", "from", "to", "contract")
    ops, out = operations(files)
    covered, cited = set(), set()
    for r in have:
        key = (r["from"].lower(), r["to"].lower())
        covered.add(key)
        if key not in arrows:
            out.append(f"{r['from']} -> {r['to']}: has a contract but no relationship in the model")
        if not r["contract"]:
            out.append(f"{r['from']} -> {r['to']}: name the contract, or write TBD and add an open question")
        for ref in re.findall(r"[\w.-]+\.json#\w+", r["contract"]):
            cited.add(ref)
            if files and ref not in ops and ref.split("#")[0] in {f.name for f in files}:
                out.append(f"{r['from']} -> {r['to']}: {ref} is not in that file")
    for key, r in arrows.items():
        if key[0] not in people and key not in covered and re.search(REMOTE, r.get("technology", ""), re.I):
            out.append(f"{r['from']} -> {r['to']}: crosses a process over {r['technology']} but has no row in Contracts")
    out += [f"{ref} ({ops[ref]}): no relationship in the model uses it" for ref in sorted(set(ops) - cited)]
    return out


def mermaid(doc):
    """One flowchart per view, from the same rows the check reads."""
    known = {r["element"].lower(): r for r in rows(doc, "system context", "element")}
    for name in ("System context", "Containers", "Components"):
        here = rows(doc, name.lower(), "element")
        arrows = rows(doc, name.lower(), "from", "to")
        if not here:
            continue
        inside = {r["element"].lower() for r in here}
        known.update({r["element"].lower(): r for r in here if name != "System context"})
        used = dict.fromkeys([r["element"] for r in here] + [r[k] for r in arrows for k in ("from", "to")])
        ids = {e.lower(): f"n{i}" for i, e in enumerate(used)}
        text = lambda t: t.replace('"', "'").replace("<", "&lt;")

        def node(e):
            r = known.get(e.lower(), {})
            person = r.get("type", "").lower() == "person"
            store = re.search(r"\b(sql|postgres\w*|mysql|sqlite|mongo\w*|redis|database|store|s3|dynamo\w*)\b", f"{e} {r.get('technology', '')}", re.I)
            label = f"{text(e)}<br/><small>{text(r.get('technology') or r.get('type') or '')}</small>"
            a, b = ('(["', '"])') if person else ('[("', '")]') if store and name != "System context" else ('["', '"]')
            return f"{ids[e.lower()]}{a}{label}{b}"

        print(f"%% {name}\nflowchart TB")
        if name == "System context":
            print(*(f"  {node(e)}" for e in used), sep="\n")
        else:
            print("  subgraph inside [Inside]", *(f"    {node(e)}" for e in used if e.lower() in inside), "  end", sep="\n")
            print(*(f"  {node(e)}" for e in used if e.lower() not in inside), sep="\n")
        for r in arrows:
            tech = f"<br/><small>{text(r['technology'])}</small>" if r.get("technology", "").lower() not in ("", "n/a") else ""
            print(f'  {ids[r["from"].lower()]} -->|"{text(r["description"])}{tech}"| {ids[r["to"].lower()]}')
        print()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", type=Path)
    p.add_argument("--openapi", type=Path, action="append", default=[], help="OpenAPI document as JSON. Repeat for several")
    p.add_argument("--all", action="store_true", help="Show every finding")
    p.add_argument("--mermaid", action="store_true", help="Print a Mermaid diagram for each view")
    a = p.parse_args()
    doc, code = sections(a.file.read_text(encoding="utf-8")), 0
    if a.mermaid:
        return mermaid(doc)
    for name, required in SECTIONS:
        body, found = doc.get(name.lower()), []
        contracts = name == "Contracts" and (body or a.openapi)
        if not body and not required and not contracts:
            continue
        if not body:
            state, found = "WRITE", [f"add `## {name}`" + (" (write None if there are none)" if name == "Open questions" else "")]
        if contracts:
            found += check_contracts(doc, a.openapi)
        elif body and name == "Open questions":
            found = check_questions(body)
        elif body:
            found = check_views(name, body, doc) + (check_components(doc) if name == "Components" else [])
        state = "WRITE" if not body else "FIX" if found else "OK"
        if state != "OK":
            code = 1
        if state != "OK" or a.all:
            print(f"{state:5} {name}")
            for f in found:
                print(f"      - {f}")
        if code and not a.all:
            break
    if not code:
        print(f"{a.file}: every section passes")
    sys.exit(code)


if __name__ == "__main__":
    main()
