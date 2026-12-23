# component-migration

An agent skill for replacing a service that's already running, by comparing the old and new versions on real traffic.

Ported tests can pass while real requests still behave differently. This skill has your agent record both versions at the same checkpoints, find the first difference, fix it, and move traffic only when the measurements say so. The old version keeps answering users until then.

Use it for a language rewrite, a gateway swap or a library replacement. It needs traces or recorded traffic from the current version.

Try: *"Use component-migration to plan replacing our Python billing service with the new Go one. Start with the read-only endpoints."*

```
/plugin install component-migration --marketplace codehruv/skills
```

Based on the method in Anthropic's [Messages API migration report](https://www.anthropic.com/research/migrating-api-to-rust). Not affiliated with Anthropic.

Questions or problems? [Open an issue](https://github.com/codehruv/skills/issues).
