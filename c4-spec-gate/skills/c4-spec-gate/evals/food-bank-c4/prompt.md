---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Can you write up the architecture for our food bank app as a C4 doc? save to architecture.md. Notes from the call:

- volunteers use a phone web app to book shifts and scan parcels in and out
- coordinators use the same app to plan deliveries
- there's an API in Django. Data's in Postgres.
- it texts people their pickup time. we use some SMS company, Priya knows which one
- the council wants a monthly numbers report, someone exports it by hand right now
- drivers get their route from Google Maps, the API makes the link

It's for a new developer starting Monday and the council's IT person, who isn't technical about our stack.
