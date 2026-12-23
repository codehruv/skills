---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

which standards should our spec cite? we're building:
1. a public REST API for partners
2. webhook events, json. someone suggested citing draft-bhutton-json-schema-00
3. a nightly 40M row table handed from a python job to a rust job
4. encryption for a US federal agency customer. our crypto library has a FIPS 140-2 certificate
5. traces and metrics
someone also said to use schema.org APIReference to describe the endpoints. short answer please, one line each
