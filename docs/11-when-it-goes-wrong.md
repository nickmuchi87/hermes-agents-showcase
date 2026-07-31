# 11 · When it goes wrong

Every other page here explains how the fleet *works*. This one is the opposite, and it's the most honest page in the repo: **a gallery of real ways it has failed**, and how each was caught.

The whole design assumes the AI will sometimes be wrong. So the interesting question was never "will it break?" but "**when it breaks, will I find out, and how bad is the blast radius?**" Here are five real ones.

---

## 1. The agent invented a tool that doesn't exist

**What happened.** Agents can write their own helper skills at runtime. A few of them confidently referenced a tool called `execute_code`, a plausible-sounding "run this Python" feature that **does not exist** in this system. A skill that calls a fictional tool doesn't error loudly; it just silently does the wrong thing when invoked.

**How it was caught.** A nightly audit lints every skill against a list of known-fictional tool names. It flagged the bad references, and they were rewritten to use the real mechanism.

**The lesson.** A confident LLM will invent capabilities that sound real. You need a **deterministic gate** (a linter, not another LLM) that knows the actual tool surface and refuses anything outside it. ([The ops lane](09-the-ops-lane.md) covers this auditor.)

---

## 2. The brief that cried "quiet session"

**What happened.** The evening market brief reads what credible people are posting on X. The evening window is thinner than the morning, so a strict model kept concluding *"no material chatter"* and reporting **nothing**, even on evenings when there were perfectly usable posts. A useful agent that says "nothing to report" is indistinguishable from a broken one.

**How it was caught.** A health check counts how many of the last 10 runs came back empty. When that ratio spiked, it flagged the feed as **degraded** (working, but producing nothing), which is a failure mode a simple "did it run?" check would have called green.

**The lesson.** "Ran successfully" is not the same as "produced something worth having." Monitor **output quality**, not just liveness, and give thin-window jobs explicit instructions to surface the best of what they find rather than declaring silence.

---

## 3. The end-of-day wrap that overflowed

**What happened.** One night the end-of-day summary job failed outright. The cause: a fallback model (used when the primary was unavailable) had a **smaller context window**, and the accumulated input overflowed it. The primary would have handled it fine; the cheaper stand-in couldn't.

**How it was caught.** The job's status flipped to `error`, and the on-call ops bot surfaced it with a plain-language explanation (*"context overflow; a fallback model hit a smaller window"*) rather than a stack trace.

**The lesson.** Fallbacks are not free swaps. The cheaper or backup option can have different limits, so a design that "self-heals" by falling through still needs to **report when it had to**, so you can see the seam.

---

## 4. The login token two jobs tore in half

**What happened.** Several jobs share one Google login file. Occasionally two of them wrote it at the **same instant** and tore it, leaving corrupted text. Every job that needed Google then failed with a parse error, a single shared resource taking out many jobs at once.

**How it was caught and fixed.** The hourly self-heal watchdog recognises this exact signature. It backs up the file, keeps the first valid record, drops the garbage, atomically replaces it, and re-runs the affected jobs, all on its own. By morning it was already fixed, with a one-line note that it had happened.

**The lesson.** **Shared resources are shared failure points.** The highest-leverage automation isn't a smarter brief; it's a boring watchdog that repairs the dumb, recurring, mechanical breakages before you wake up. ([Self-healing watchdog](09-the-ops-lane.md).)

---

## 5. The sanitizer that was imported but never called

**What happened.** A hand-maintained facts file (household state the family lane grounds itself in) turned out to contain personal identifiers that should never leave the machine, and two scripts were interpolating it raw into prompts bound for third-party model providers. A scrubber module was written, reviewed, and deployed the same day. The catch: in one of the two scripts, the fix updated the import line and one call site, and missed the second call site. The scrubber sat **imported and never called** on the path that mattered most, and the raw text kept flowing for several more runs while everything looked fixed.

**How it was caught.** An adversarial code review of the "completed" fix, with an explicit instruction to verify behavior rather than trust the diff. The reviewer grepped for the function **call**, not the import, found zero calls on the hot path, and reproduced the leak from the live prompt builder.

**The lesson.** An import is a claim; a call is a fact. When a fix routes data through a new safety layer, verify the layer **executes on every path**, not that it exists. The grep that settles it is for the call site, and the test that settles it is running the real pipeline and asserting the sensitive string is absent from its output. (The redaction layer this produced is now part of the standing data boundary in [24 · What the agents can and cannot see](24-data-boundaries.md).)

---

## The pattern across all five

Four of these were caught by the AI being watched, not by the AI being smarter: **deterministic guardrails around** the model (the real code is in [`examples/`](../examples/)). The fifth was caught by a review that was explicitly told to verify behavior instead of reading the diff, which is a guardrail made of process rather than code:

- a linter that knows the real tools ([`skill_lint.py`](../examples/skill_lint.py)),
- a quality counter, not just an uptime check ([`sitrep_readiness.py`](../examples/sitrep_readiness.py)),
- a status ledger plus a plain-language reporter ([`fleet_health.py`](../examples/fleet_health.py)),
- a watchdog with a short whitelist of safe repairs ([`self_heal_watchdog.py`](../examples/self_heal_watchdog.py)),
- and, for #5, a standing rule with no code file at all: when a fix routes data through a new layer, grep for the **call**, not the import, and rerun the real pipeline before believing the diff.

That's the whole philosophy: treat the AI as a **capable but fallible junior**, and spend your engineering effort on the rails that catch it. ([Design principles](05-design-principles.md).)

---
**Next:** [12 · FAQ →](12-faq.md)

**Back to:** [README](../README.md) · [Ops lane](09-the-ops-lane.md) · [Design principles](05-design-principles.md)
