# Skills

Eight agent skills I use for learning, writing, design and engineering. Each one is a folder of plain Markdown, with a few small scripts.

| Skill | What it does |
|---|---|
| [joyful-learning](joyful-learning/) | Learn an idea through a small scene or comic page about the exact thing you got wrong. |
| [joyful-media](joyful-media/) | Turn a teaching scene into an illustrated comic, film or song, with a price and your yes first. |
| [ux-scout](ux-scout/) | Explore a website like a new visitor and report what works, including error, empty and offline screens. |
| [c4-spec-gate](c4-spec-gate/) | Describe a system with C4, set module boundaries and write the contracts, one checked section at a time. |
| [short-content-posting](short-content-posting/) | Find ideas for short videos, write scripts you can shoot and learn from the results. |
| [youtube-transcribe](youtube-transcribe/) | Turn a caption file or your own recording into readable Markdown with linked timestamps. |
| [paper-writing](paper-writing/) | Plan, draft or review a paper or long post for a busy, skeptical reader. |
| [component-migration](component-migration/) | Replace a running service by comparing the old and new versions on real traffic. |

## Install

In Claude Code:

```
/plugin marketplace add codehruv/skills
/plugin install joyful-learning@codehruv-skills
```

For another agent, copy the folder inside a skill's `skills/` directory to wherever your agent looks for skills.

## Make an agent stick to the steps

[skill-gate](https://github.com/codehruv/skill-gate) is an optional server that hands your agent one step at a time, checks its evidence and waits for you where a person has to say yes. It has gates for four of these skills.

## How far they've been tested

Seven of the skills come with test prompts in their `evals/` folders. In single runs, `joyful-learning` made a big difference and the others made a small one. Those runs were before its illustrated comics and films moved into `joyful-media`. `component-migration` hasn't been tried on a real migration yet. If you try it, please open an issue and say how it went.

## Credits and license

Each skill's own page or instructions name the people and projects it learned from. None of them endorse these skills.

[MIT](LICENSE)
