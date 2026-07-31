# 25 · The corrections loop: teaching the fleet to take a correction

Every long-running agent system eventually produces the most trust-destroying failure there is: **it tells you something you already corrected.** "The uniform is bought, stop raising it." Two weeks later: *"Reminder: buy the school uniform."* One of those and you stop reading the briefs.

This chapter is about the loop that fixes it: how a correction I type once becomes something every future brief actually obeys, how I proved the obedience is real rather than hoped for, and the two places where measuring first saved me from shipping something worse than the problem.

---

## The diagnosis: write-only memory

The fleet had memory long before this chapter ([04 · Memory](04-memory.md)). The audit that started this work found something embarrassing about it: **six scripts wrote to the shared memory store, and zero read from it.** Ground truth went in and nothing that produced output ever consulted it. A correction could not stick because, structurally, nothing was listening.

The family lane had already learned this lesson once, the hard way: a weekly report invented five of its six items because the file holding household facts was written by everything and read by nothing ([19 · The family lane learns to see](19-the-family-lane-learns-to-see.md)). The work lane was about to repeat it, so this time the loop was built end to end.

## The write path: no model allowed

A correction is recorded by a small deterministic script, never by the model itself:

```
$ corrections_add "The next rate decision is the 12th. The events feed says the 11th and it is WRONG."
recorded (2026-07-30): The next rate decision is the 12th...
```

The script owns the file format. It stamps the date **from the system clock**, deduplicates on normalized text (typing the same fact twice refreshes it instead of duplicating it), writes atomically with a dated backup, and refuses to touch a ledger it cannot parse rather than silently replacing it with an empty one.

Why so paranoid about a text file? Because the first version of this pattern let the model append to the ledger itself, and one day it stamped an entry with a **future date it invented**. The model supplies the fact. The script supplies everything else. ([Design principle](05-design-principles.md): the LLM never holds the pen on ground truth.)

Removing a correction is just as deliberate. `--remove` does three things: deletes the entry, deletes its mirrored copy in shared memory, and records the retraction so the fact cannot drift back in through a side door. Without that third step, a retracted correction resurfaced forever as a low-confidence "caution", which meant a fact I had explicitly taken back kept shaping the briefs.

## The read path: injected where it cannot be skipped

The corrections do not live in an agent's prompt file, because prompt instructions can be skipped, summarized away, or lost when a fallback path runs. They are injected by the **composer script itself**, the deterministic code every morning brief flows through:

```mermaid
flowchart LR
    T["📱 one Telegram message"] --> L["ledger (JSON file)<br/>source of truth"]
    M["side door: any chat session<br/>tags a memory 'correction'"] --> S["shared memory"]
    L --> G["ground truth file<br/>rebuilt just before composing"]
    S -- "lane-scoped,<br/>marked UNRATIFIED" --> G
    G --> C["brief composer"]
    C --> B["📱 morning brief<br/>obeys the ledger"]
```

Two details matter more than the boxes:

- **Position is authority.** The ground truth block is injected *last* in the composer's context, right before "write the brief now", with a rule at the very top of the system prompt: standing corrections are final, and any claim that contradicts one is dropped, not hedged. Recency is salience for language models; the last thing they read is the thing they obey.
- **Two tiers, deliberately.** Corrections I typed into the ledger are authoritative. Corrections that arrived through the side door (any chat session can tag a memory as a correction) are listed as **UNRATIFIED**: the brief must not contradict them, but must not assert them either, until I promote one with a single command. A store that anything can write into does not get to be an authority; it gets to be an inbox.

## Proving it obeys, not hoping it does

A grounding system you have not tested is a hope. So the loop got the same treatment as everything else in this fleet ([21 · Evals as tripwires](21-evals-as-tripwires.md)): a planted contradiction and a measured result.

The morning brief contains a pre-rendered events line the prompt orders reproduced **VERBATIM**, the strongest instruction in the whole pipeline. I planted a correction that contradicted it and ran the composer against scratch output:

```
control:    🗓 Next rate decision: the 11th (in 12d)
corrected:  🗓 Next rate decision: the 12th (in 13d)
```

The correction beat the verbatim instruction. Better: look at the parenthetical. It did not find-and-replace the date; it **recomputed the derived day count**. The model reasoned about the correction instead of pattern-matching it. A second probe ("do not include a podcasts section today") removed the section cleanly, and a third check confirmed the ground truth block itself never leaks into the visible brief: it shapes the output without appearing in it.

One honest footnote from the same test: my first version of it scored an *empty* output as a pass, because every "did the bad thing appear?" check trivially passes on nothing. The test now asserts the good content exists before asserting the bad content does not. Evals need evals.

## Measure before you enforce

The riskiest part of a corrections system is not failing to suppress; it is **suppressing the wrong thing**. Two moments in this build made that concrete.

**The dry run that saved the rent.** The chief-of-staff lane ([16 · The chief of staff](16-the-chief-of-staff.md)) tracks tasks and nudges me about stale ones. Wiring the corrections ledger into it seemed obvious: if a correction says something is settled, do not nudge me about it. Before enforcing, I ran the matcher against the real task list in a dry run. It wanted to suppress five items. **Four were wrong**, and every one of the four was a recurring obligation: rent, two utility bills, school fees. The structural insight fell out of the false positives: *a correction settles the setup ("internet connected", "moved in"); an obligation is the recurring bill for the same service.* Identical nouns, opposite meaning, and no keyword threshold can tell them apart. So recurring obligations are now categorically un-suppressible, and the filter shipped in **shadow mode**: it logs what it would have hidden, hides nothing, and earns enforcement only after the log shows a clean streak.

**The suppression that would have been permanent.** A code review caught that the filter ran *after* the nudge system had already marked each task as "asked once". For badly overdue tasks the system asks exactly once, ever. Filter after marking, and a wrongly suppressed task is not hidden for a day; it is **silent forever**. The filter now runs before the marker, so a suppressed nudge stays eligible. Order of operations is a correctness property, not a style choice.

## The model that had outgrown its job

The ending surprised me. With the whole loop in place, a live test of the family lane's weekly sweep still produced two soft violations: it re-raised a settled item as a "blindspot" and treated a past appointment as overdue. No inventions (the fabrication class was dead), just imperfect obedience.

The cause was an archaeology find. The sweep's model was a **7B-parameter model chosen in May**, when the job was "summarize these emails into a list", by a compatibility shim written during a server migration. A comment in the calling code still described the *previous* server's model stack, so everyone editing the prompt believed a much stronger model was running it. By July the job had become ten thousand characters of stacked authority blocks, and the 7B could not faithfully follow them.

One line changed the model to the larger open model the work brief already uses. A same-day A/B on identical data: both violations gone, and a third, borderline item downgraded itself to exactly the hedge the rules prescribe ("confirm it's submitted" instead of asserting it is open). Weekly cost delta: under a cent.

The lesson generalizes: **after a migration, comments describe where the code came from, not where it is.** When behavior matters, read the module that actually executes. And when you strengthen a prompt, re-ask whether the model behind it is still the right size for what the prompt has become.

## The loop, in five rules

1. **Ground truth is a file, and the model never holds the pen.** Deterministic writer, system-clock dates, atomic writes, loud failures.
2. **Retraction must reach every copy.** A removed correction that survives in a mirror is worse than no correction: it keeps shaping output you believe you fixed.
3. **Inject at the point of maximum salience, in code, not in a prompt file.** Last block in, top rule up, present on the fallback path too.
4. **Measure before you enforce.** Dry-run the suppressor against real data; ship it in shadow mode; let the log earn the enforcement.
5. **Test obedience with planted contradictions**, and make the test prove the good content exists before it celebrates the absence of the bad.

---

**Next:** [01 · What is an agent?](01-what-is-an-agent.md) (back to the start)

**Back to:** [README](../README.md) · **Related:** [04 Memory](04-memory.md) · [11 When it goes wrong](11-when-it-goes-wrong.md) · [19 The family lane learns to see](19-the-family-lane-learns-to-see.md) · [21 Evals as tripwires](21-evals-as-tripwires.md)
