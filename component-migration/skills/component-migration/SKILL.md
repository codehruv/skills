---
name: component-migration
description: Replace a running component (service, gateway, library or pipeline) by comparing the old and new versions on real traffic instead of trusting ported tests. Use when rewriting, migrating or swapping something that already serves production, such as a Python service moving to Rust or one API gateway replacing another. Not for greenfield code or schema-only migrations.
---

# Component migration

The running component is the specification. What it does with real traffic decides what "correct" means.

**One rule covers most of the danger:** run both versions on the same facts, and let only one of them change the world.

Two kinds of check decide every step:

1. **Telemetry measurements** computed from both versions at the same checkpoints and held to targets.
2. **Property-based tests** that send generated inputs, shaped like observed traffic, through both versions.

Write ordinary regression tests after you find a difference. Never use ported tests to prove parity.

## Before you start

Ask the user for anything here you can't find yourself. Don't move traffic, call paid dependencies or change production without their approval.

- **Reason:** the measured problem and the expected gain, such as memory per request. Measure the result the same way.
- **Boundary:** start with one operation that has real traffic. Prefer a boundary where the new version owns a whole path. A partial port can add crossings that cancel the gain.
- **Effects:** list every durable effect: writes, charges, emails, usage records. A 200 response proves none of them happened correctly.
- **Routing:** a per-request switch before the first irreversible effect, sticky across retries, with a way back. A feature flag works well.
- **Targets:** each measurement below, with a saved query, a target and a minimum sample size.

## 1. Observe the old version

1. Derive the interface from traffic, not documentation. Count routes, fields and modes over a dated window.
2. List callers and dependencies from traces as well as code. A quiet route may still be required.
3. Record the same typed attributes at five checkpoints in both versions:

| Checkpoint | Record |
|---|---|
| Admission | identity, permission decision, rejection status and error shape |
| Resolution | defaults, limits, routing and flags actually applied |
| Outbound | destination, method, parameters, headers, significant bytes per piece |
| Return | status, fields, event order, termination, cancellation |
| Effects | intended writes, amounts, recipients, idempotency keys, counts |

Count incomplete traces separately and leave them out of exact comparisons.

## 2. Build the checks

### Comparator

- Compare at every checkpoint and report the **first** difference. Later ones are usually consequences.
- Call nondeterministic or expensive dependencies once. Replay the old version's result into the new one. Don't learn "noise" by running the old version twice, because for generative output that hides real bugs.
- Fingerprint each difference without content: operation, checkpoint, piece, first differing byte, both lengths, whether the hash is stable, and both builds. Keep customer text, credentials and identifiers out of the record.
- Give every allowed exception an owner, a reason and an expiry date.

### Measurements

An agent's claim is never a measurement. If the sample is below the minimum, report "insufficient", not "pass".

| Measurement | Starting target |
|---|---|
| Matching comparisons out of eligible ones, per checkpoint and feature | 99.5% overall, 100% for admission and effects |
| Requests with a duplicate effect | 0 |
| Requests where the permission decision differs | 0 |
| Rejections that agree on status and error type | 100% |
| Streams that end correctly, in order, with usage present | 100% |
| Billed fields that are present and equal | 100% |
| Added latency at p50 and p99 | the budget you set |
| Memory and CPU per request | the gain you promised |

These are starting points. Agree on them with the user.

### Properties

Generate inputs from the observed interface, weighted by real traffic and biased toward rare features and boundaries.

- **Differential:** every checkpoint matches, using the same comparator.
- **Invariant:** effects happen at most once, streams end, usage adds up, rejected requests never reach a dependency.
- **Metamorphic:** changes that shouldn't matter don't, such as splitting an event across chunks or retrying with the same idempotency key. Include key order or whitespace only if the reference ignores them.

Keep each shrunk failure as a regression seed.

### Prove the checks can fail

In a test double, break a default, omit a field, duplicate a write and split a stream event. If the checks miss any of the four, fix them before you trust a result.

## 3. Shadow safely

1. Give both versions the same configuration, identity and read snapshot.
2. Let only the old version reach real dependencies. Match each dependency call from the new version to a recorded one, compare the arguments, then replay the result.
3. Block the new version's writes and collect them as intended effects. Treat an unexpected dependency call as a difference and stop that comparison.
4. Answer the client only from the old version. Cap shadow time and memory, drop shadow work under load, and count what you drop.

## 4. Turn differences into work

- Group records by fingerprint and split them by build. Fix the largest group, then regroup, because it may have hidden others.
- Give each new fingerprint one owner.
- Report matches out of **eligible** comparisons, with exclusions named. The rate may fall before it rises.
- Count affected requests separately from distinct bugs.

## 5. Run three loops

**Inner: does this edit fix it?** Work locally and fast. From the fingerprint alone, guess the cause and write your own input that triggers it. If you can't reproduce the *same* fingerprint, form a new guess. Then edit until both versions match, and add a test that fails before the fix and passes after.

**Review.** A separate reviewer, human or a different model, checks each fix before it merges. Matching outputs can be gamed, so ask:
- Is this a real fix or a special case for the reproduction?
- Does it loosen the comparator, a property or a target?
- Is the difference a bug or a deliberate change? The user decides deliberate changes.

**Outer: is it gone in production?** Replay captured traffic, then shadow live traffic. Define the window by eligible count per feature, not hours. Zero eligible requests means unverified. Close a fingerprint after repeated clean windows and reopen it if it returns.

**Learning: why does it keep happening?** Turn a repeated correction into a rule, a search for the same mistake elsewhere, and a test or lint. Until cutover, any change to the old version needs a matching change in the new one or a recorded exemption.

## 6. Move traffic

Start with internal callers and move one group at a time.

- **Advance** when every measurement meets its target with enough samples, rare features have tests, and the user has approved.
- **Pause** when samples are small, comparisons are being dropped, or the old version changed.
- **Roll back** on a permission error, duplicate effect, data loss or missed target. Route new work back, drain what's in flight and reconcile uncertain writes. Never blindly resend them.
- **Retire** the old version only after fallback traffic stays at zero for the agreed window and a rollback drill has passed.

Finish with a **cutover record**: which callers moved, what still differs, who accepted each difference, and how to go back.

## Common mistakes

- **Trusting ported tests.** They can be weakened as they're ported, and they miss feature combinations. Anthropic's rewrite passed about 98% of its tests while only about a quarter of production inputs matched.
- **Comparing status codes.** Compare effects.
- **Skipping this for an off-the-shelf replacement.** The fixes move to configuration and adapters, but the comparison is the same.
- **Assuming a tolerant consumer means small differences are safe.** A language model accepts almost any prompt, so a changed byte can alter the answer without an error.

## Source

This skill generalizes the method in Anthropic's [report on migrating the Messages API to Rust](https://www.anthropic.com/research/migrating-api-to-rust). The targets, property categories and cutover rules are additions. It isn't affiliated with or endorsed by Anthropic.
