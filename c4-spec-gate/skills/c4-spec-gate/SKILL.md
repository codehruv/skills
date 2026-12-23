---
name: c4-spec-gate
description: Model a software system with C4, split it into modules with enforced boundaries, and turn its arrows into interface contracts, checking one section at a time. Use when someone wants an architecture doc or diagram, a C4 model, a system description for a new developer, a module design or an API contract, asks whether the architecture and the OpenAPI file agree, or needs to pick a standard such as OpenAPI, JSON Schema, Google AIPs, Arrow, OpenTelemetry or NIST controls. Not for a quick sketch that nobody will build from.
---

# C4 spec gate

An architecture document written in one go hides its holes. Write one section, check it, fix it, then move on. Two rules keep the check honest:

1. **Fix the design, not the wording.** If a check fails, find out what's true. Rewording until it passes only moves the bug into the code.
2. **Never invent a fact to fill a cell.** Write `TBD` and add an open question. Name the person or role most likely to know, such as "whoever exports the report today", so the next step is a conversation. An honest gap is useful. A made-up supplier isn't.

Decisions belong to people. Draft options and give a recommendation, but don't mark your own proposal as agreed.

## Choose where to start

| They have | Start with |
|---|---|
| An idea, notes or a running system | System context, then Containers |
| A codebase that's getting tangled | Components, with [references/modules.md](references/modules.md) |
| An agreed model and work about to start | Contracts |
| A finished document or an API file | Run the check on it, then look past the script |

Ask who will read it. Most teams need only the first two views. Make the smallest document that lets that reader decide or build something.

## The loop

1. Read the section's rules in [references/c4.md](references/c4.md).
2. Write that section from the user's facts. Keep what's true today apart from what's planned.
3. Run the check. It prints the first section that needs work. Add `--all` to judge a finished document.

   ```sh
   python3 scripts/check.py architecture.md
   python3 scripts/check.py architecture.md --openapi openapi.json
   ```

4. Do what it says, then run it again. When it passes, continue to the next section you need.

5. Draw it. `python3 scripts/check.py architecture.md --mermaid` prints a diagram for each view from the same tables, so the picture can't disagree with the text. Put each one in a ```` ```mermaid ```` block at the top of its section, and print them again after changing a table.

If the user wants the whole draft at once, write every section, then run the check with `--all`.

## Look past the script

The script finds undeclared elements, vague arrows, technology in the wrong view, circular components, and arrows without contracts. It can't tell whether the design is any good. Ask:

- Walk one real task from start to finish. Is there an arrow and an operation for every step, including signing in?
- What happens when each connection is slow, down or repeated?
- Who may do each action, and what does a denied person see?
- Which store owns each fact? Two owners means a sync problem.
- What does a person still do by hand? Show it as it is.
- Which outside service would hurt most if it disappeared?

Tell the user the one or two answers that matter most, not all of them.

## From picture to contract

An arrow is a promise somebody has to keep. For each arrow that crosses a process:

1. Name the operation, its request, its response and its errors.
2. Write the contract before the handler: OpenAPI for HTTP, JSON Schema for messages. Declare the security of every operation, including public ones.
3. Add a row to `## Contracts`, then run the check with `--openapi`. It finds arrows with no contract, operations no arrow explains, and operations missing security, errors or fields.
4. Lint the contract, and generate or validate code against it. The contract file is the source of truth.
5. Set targets such as latency or error rate only when someone has chosen them.
6. After release, compare real calls with the arrows. A call with no arrow is an undocumented dependency. An arrow with no calls hasn't been observed yet, which isn't the same as passing.

For arrows inside one process, read [references/modules.md](references/modules.md) and let the compiler or a lint rule hold the line.

Read [references/standards.md](references/standards.md) when choosing a standard, or when a document cites one. Several popular links point to old versions.

## Hand over

Lead with what's settled and what isn't. Give the file, the check's result and the open questions with their owners, most consequential first.
