# 11 · When it goes wrong

Every other page here explains how the fleet *works*. This one is the opposite, and it's the most honest page in the repo: **a gallery of real ways it has failed**, and how each was caught.

The whole design assumes the AI will sometimes be wrong. So the interesting question was never "will it break?" but "**when it breaks, will I find out, and how bad is the blast radius?**" Here are eight real ones, in the order they happened.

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

## 6. The upgrade that took all four lanes down, fifty alerts at a time

**What happened.** The agent runtime keeps a few local patches on top of the upstream code. When upstream updates, a small script re-applies them before each lane starts. One morning an update landed, one patch no longer applied cleanly, and the re-apply tool did something I hadn't read the manual for: on a conflict it **writes the conflict markers into the source file and leaves it there**, *then* reports failure. The script treated failure as "log it and alert", so a core config module now literally contained `<<<<<<< ours` on a line by itself. That's a syntax error. Every lane imports that module on startup, so every lane died on import, the service manager restarted each one six times, each restart re-ran the patch step, and each re-run sent another alert. Four lanes, six restarts, two conflicting patches: about fifty identical messages, and behind them, **no morning brief, no family alerts, no study brief**, for the best part of an hour.

**How it was caught.** By the noise, honestly. Fifty copies of the same alert are hard to miss, and the first thing I checked was not the patch but the service status, which is where the real headline was.

**The lesson.** Two, actually. First, a tool that fails *after* mutating state needs its caller to undo the mutation; "non-zero exit" is not the same as "nothing happened". The script now reverts the patch's own target files on conflict, so a bad patch leaves the tree clean and the lane starts without it. Second, **an alert with no dedup is a denial-of-service on your own attention**: the fifty messages made the incident feel like a patch problem when it was an outage. The alert now fires once per conflict per hour, and the very next thing it says is whether the lane is up.

---

## 7. The fallback that was too good at its job

**What happened.** The heaviest thinking in the fleet runs through a flat-rate subscription to a frontier model, via that model's own command-line tool ([many minds, one call](18-many-minds-one-call.md)). One day the subscription's login token was **revoked server-side** while its printed expiry date was still two days in the future. The code's pre-flight check decodes that expiry and compares it to the clock, so it passed the token every time, and every call then failed with *"your refresh token was revoked"*. By design, anything that calls that tier falls back to a cheaper model on error, so **every brief still landed on time**. Only their quality dropped: the chair that arbitrates the council, the critic that re-reads briefs against their sources, the on-demand `deep:` answers, all quietly running on the understudy. For about sixteen hours, nothing surfaced it.

**How it was caught.** A human noticing the `deep:` answers were thinner than usual, and going to look.

**The lesson.** **Expiry and validity are different questions.** Decoding an expiry answers "has this aged out", never "has the issuer killed it"; revocation is invisible client-side, and the only signal is the provider's error text on a real call. So the pre-flight check stays (it's free and catches the aged-out case), *and* the post-call error is now classified for revocation markers, and both route to the same "re-run the login" outcome. The wider rule is the one that stings: **a fail-safe tier is invisible when it dies.** Anything that degrades gracefully needs a staleness tripwire on its own audit log, sized off the longest *observed* healthy gap (here 23½ hours, so the threshold is 30), not a round number someone liked.

---

## 8. The bill that went quiet, and the bot that blamed the wrong thing

**What happened.** The family lane's job is partly to make sure bills get paid. A regulator's annual review fee fell due and was missed; the late fee was larger than the fee. When I asked the family bot what had happened, it told me confidently that the sender **"wasn't on the watch list"**. That was false. The sender, the entity, and the words "invoice" and "overdue" had all been in the sweep's prompt for weeks, and the sweep's own run logs showed it had *found* the email, pushed one limp line about it, and then on two later runs reasoned *"already an open item in the ledger, not a new arrival, so I won't re-flag it"* and gone silent. The bot diagnosed its own failure without reading its own logs.

The real causes were two, and neither was the watch list. In code, the nudge logic was an old ask-once version: anything more than fourteen days overdue was **silenced forever** after a single ask, which is sensible for "renew the library card" and catastrophic for money. In the prompt, a skill rule about not nagging over stale action items had been used by the model to *justify* the silence, cross-referenced against a frozen list of open items that was itself three weeks stale.

**How it was caught.** The late fee. Then, to find the real cause, grepping the `## Response` half of each run's output file rather than the file as a whole, because the prompt is echoed into the same file and a naive grep hits the prompt and reports a false "it was watching for that".

**The lesson.** Three. **Money is never stale**: bills and anything flagged high-stakes are now exempt from the ask-budget and keep being asked about every few days until the item is closed; closing the task is the only thing that stops it. **Switching that on naively would have re-fired every long-dead task at once** (31 nudges in one brief against the live ledger, mostly June junk), so the exemption is by category, and ancient non-money tasks keep the old one-ask silence on purpose. And **verify a bot's post-mortem before believing it**: an agent explaining its own failure is generating a plausible story, not reading a log, unless you make it read the log. The `inbox_sweep` job and the monthly `bill_reconciliation` in the [schedule](06-the-schedule.md) are the shape this left behind.

---

## 9. Two accounts, one reminder

**What happened.** We changed electricity plan, which the supplier handled by closing one account and opening another. The family lane tracked "the electricity bill" as one standing obligation. Paying the old account's final bill told the lane the obligation was met and rolled the next reminder three months out. The new account, which bills monthly, sent its first bill five days later. The inbox sweep read that email, said nothing about it, and added it to its own list of things already reported, so every later sweep skipped it.

**How it was caught.** By me, reading the bill.

**The lesson.** Two. **An obligation is an account, not a category**: the list of who we pay now carries the account number, and a weekly check compares it with what the mail shows. And **a model's memory of what it has already told me cannot be something the model writes**: that list was maintained by the prompt, so a single wrong entry made the miss permanent. Behind the sweep there is now a model-free guard that lists bill-type emails by subject and asks three plain questions: paid, tracked, mentioned? It was itself broken by a reviewer before it ever ran: its first version read "has not been paid" as a payment.

## 10. The question that filled the disk

**What happened.** During a routine check I ran a history search inside a very large code repository on the server, as a side question. My connection timed out and I moved on. The command did not. It ran for over half an hour, used a third of the memory and held about 23 GB of disk in temporary files that the usual disk tools could not see. The disk reached 100%. Five timers failed and four small state files were cut to zero length.

**How it was caught.** By the hosting provider's automated email, and then by me. The fleet's own disk alarm fired at the same moment and could say only "full", not why.

**The lesson.** **A command that times out on your side keeps running on theirs.** Every open-ended remote command now gets a time limit on the server, and after any timeout the first step is to look for what was left behind. The state files survived because each one's loader treats an empty file as "start fresh" instead of crashing, which was luck I have since made deliberate. And a rule for reading the symptom: *disk suddenly full, but the folders do not add up to it* means a process is holding hidden space, so look at long-running processes before deleting anything.

## 11. "Graded" is not "submitted"

**What happened.** The MBA lane closed an assignment I had not handed in. A professor's comment on the missing work arrived as a "grade changes and new comments" notification, and both the mail sweep and the course-platform reconcile read "graded" as done.

**How it was caught.** I looked at the platform that afternoon and submitted on time. Nothing in the fleet would have caught it.

**The lesson.** Two independent checks are not independent if they trust the same word. Only a submission timestamp closes course work now, and an unattended job cannot mark it done without one. The whole story, and what it led to, is [27 · Proof, not promises](27-proof-not-promises.md).

---

## The pattern across all eleven

Most of these were caught by the AI being watched, not by the AI being smarter: **deterministic guardrails around** the model (the real code is in [`examples/`](../examples/)). Two were caught by process rather than code, a review told to verify behavior instead of reading the diff, and a human reading a log the bot should have read. And two, the outage and the missed bill, were caught the expensive way, by their consequences, which is why each of them now has a guardrail that didn't exist before:

- a linter that knows the real tools ([`skill_lint.py`](../examples/skill_lint.py)),
- a quality counter, not just an uptime check ([`sitrep_readiness.py`](../examples/sitrep_readiness.py)),
- a status ledger plus a plain-language reporter ([`fleet_health.py`](../examples/fleet_health.py)),
- a watchdog with a short whitelist of safe repairs ([`self_heal_watchdog.py`](../examples/self_heal_watchdog.py)),
- for #5, a standing rule with no code file at all: when a fix routes data through a new layer, grep for the **call**, not the import, and rerun the real pipeline before believing the diff,
- for #9 to #11, the shape described in [27](27-proof-not-promises.md), [28](28-the-door.md) and [30](30-boring-on-purpose.md): a plain rule behind every model verdict, a time limit on everything, and a second reader before it ships,
- for #6, a patch step that reverts what it touched on failure, and an alert that dedups and leads with whether the lane is up,
- for #7, an error classifier next to the expiry check, and a staleness tripwire on the fallback tier's own log,
- and for #8, a category exemption in the nudge budget (money never goes quiet) and the habit of reading the bot's logs before its explanation.

That's the whole philosophy: treat the AI as a **capable but fallible junior**, and spend your engineering effort on the rails that catch it. ([Design principles](05-design-principles.md).)

---
**Next:** [12 · FAQ →](12-faq.md)

**Back to:** [README](../README.md) · [Ops lane](09-the-ops-lane.md) · [Design principles](05-design-principles.md)
