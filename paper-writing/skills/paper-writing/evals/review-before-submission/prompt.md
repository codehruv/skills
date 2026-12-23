---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

submitting draft.md friday. be the mean reviewer for me, what gets it rejected? don't rewrite it, just tell me

draft.md:

````markdown
# Tidepool: A Novel Cache for Bursty Workloads

## Abstract
Caches are important. We present Tidepool, a novel cache that is much faster than existing systems.

## 1. Introduction
Memory has been getting cheaper for decades, and many systems use caches. LRU was described in the 1960s. Since then many policies have been proposed.

Bursty workloads evict useful entries. Tidepool holds new entries in a small waiting area until they are asked for a second time.

We make the following contributions:
1. A two-stage admission policy for bursty workloads.
2. A proof that the waiting area never exceeds 5% of memory.
3. An evaluation on production traces showing a 31% higher hit rate.

## 2. Design
New keys enter the waiting area (WA). On a second request within the window, a key moves to the main area. The WA is a ring buffer sized at 5% of memory by default. Operators can change this.

## 3. Evaluation
We replayed a synthetic Zipf trace with bursts on one machine. Tidepool's hit rate was 0.72 and LRU's was 0.55. It was observed that latency was good.

Tidepool assumes that keys are at most 64 bytes.

## 4. Related work
TinyLFU also uses admission control.

## 5. Conclusion
Tidepool is a novel cache that improves bursty workloads.
````
