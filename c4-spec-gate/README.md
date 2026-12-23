# c4-spec-gate

An agent skill for turning notes or a running system into an architecture document that people can build from.

It writes a [C4 model](https://c4model.com) one section at a time and checks each one. The bundled script finds boxes nothing connects to, vague arrows, circular modules, calls with no contract, and API operations your diagram never mentions. Unknowns become questions with an owner instead of confident guesses.

It also has a short guide to [the standards worth knowing](skills/c4-spec-gate/references/standards.md), from OpenAPI to NIST, with when to use each and which popular links are out of date.

Try: *"Use c4-spec-gate to check whether architecture.md and openapi.json agree."*

```
/plugin install c4-spec-gate --marketplace codehruv/skills
```

The script needs Python 3.10 or later and nothing else. It never uses the network.

The C4 model is by Simon Brown. This project isn't affiliated with him or with any standards body.

Questions or problems? [Open an issue](https://github.com/codehruv/skills/issues).
