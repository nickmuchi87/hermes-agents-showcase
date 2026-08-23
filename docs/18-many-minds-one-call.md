# 18 · Many minds, one call: getting several AIs to vote

The [AI PM](14-the-ai-pm.md) uses **one** flagship model to deliberate over the day's signals. A newer experiment asks a different question: what if **several** different models each form a view, and then we fuse those views into a single decision? In the literature this is called a *mixture-of-agents*; here it's a third "engine" the PM can run.

> **Several models propose; one synthesis decides, and if the panel gets confused, it quietly falls back to the trusted single model.** A decision always ships.

## The shape

```mermaid
flowchart TB
    sig["📡 the day's EM signals"] --> panel
    subgraph panel["a panel of different models, each forms a view"]
        direction LR
        m1["model A"]
        m2["model B"]
        m3["model C"]
        m4["model D"]
    end
    panel --> syn["🧪 synthesis<br/>fuse the views into one decision"]
    syn --> ok{parsed<br/>cleanly?}
    ok -->|yes| memo["📱 the memo"]
    ok -->|"no"| fb["↩️ fall back to the<br/>proven single-model decision"]
    fb --> memo

    classDef ai fill:#ede7f6,stroke:#5e35b1;
    class panel,syn ai;
```

## Why bother at all

- Different models have different blind spots and habits. A panel can be **steadier** than any single one having an off day.
- But it isn't free: more models means more cost, and more ways to fail (one model returns garbage, or wraps its answer in formatting that breaks the parser).

## How it's kept safe and cheap

Same discipline as the rest of the fleet ([design principles](05-design-principles.md)):

- **It's gated.** It only fires on verified signals, at most once a day.
- **It's an A/B canary**, running *alongside* the proven single-model engine, not replacing it.
- **It auto-falls-back.** If the fused output can't be parsed cleanly, the PM uses the single-model decision instead, so a confused panel never means a missed memo.
- **It's cheap per run**, a couple of cents.

## The honest state

- **This is a trial, not a verdict.** It is *not* yet proven to beat one good model.
- **Early on it fell back a lot.** The panel kept wrapping its answers in formatting (code fences, preambles) that the parser choked on; the fix was a more forgiving parser plus a wider panel. Every one of those fall-back days still shipped a valid decision, which is exactly why the fallback exists.
- **The open question** is the whole point: does a panel of models actually produce better calls than a single strong one, cheaply enough to justify the extra moving parts? That's what the A/B is for.

## Where the council pattern spread

The panel idea graduated from experiment to workhorse in one place: the MBA lane's **weekly course notes**, where several budget models each read the week's materials and a judge fuses their drafts behind a citation gate (the full story is in [20 · The study companion](20-the-study-companion.md)). Scheduled, bounded, once a week: exactly the kind of heavy task where spending a dollar on several models beats spending a cent on one.

## Two upgrades the council needed: a chair, and a critic

Running the panel for a couple of months exposed two things a vote cannot do.

**A panel can't resolve a disagreement honestly.** When drafts differ, "fuse them" quietly becomes "average them" or "go with the majority", and neither is the same as "which one is *true*". So the council gained a **chair**: a stronger model that receives every draft *and the source material they were written from*, and is told to resolve disagreement against the source, never by majority, and to drop any claim no draft can support. Panel first, chair second, and if the chair fails for any reason (quota, login, a parse error) the pre-existing chain runs unchanged, so a decision still ships. The chair runs on a flat-rate subscription through its own command-line tool, the same one `deep:` uses below, so its marginal cost is zero.

**A panel can't catch a fabrication.** This one is subtle and it's why the fleet has a second, different kind of second opinion. If a brief says "school closes early Thursday" and the email said Friday, a panel of models that all *lack the email* will confidently agree on Thursday. Consensus is not evidence. So finished briefs now get a **critic**: one model, handed the finished brief *plus every input the brief was required to use*, asked a single question, "where in the source is each of these claims?", and reporting anything `INVENTED`, `CONTRADICTED` or `STALE`. Tested with planted fabrications it caught four of four in eleven seconds, including a wrong weekday derived from a right date, with zero false alarms on a clean brief.

Three things about the critic turned out to matter more than the model behind it:

1. **Feed it everything the brief was *told* to use**, including the standing facts and yesterday's brief, or every correct continuity claim looks invented and the flag trains you to ignore it. The fastest way to kill a safety check is a false positive on a good day.
2. **Its input is third-party text**, school emails, newsletters, whatever landed, so it is a prompt-injection path with an authoritative-looking output. The source is fenced with a nonce and labelled data, and the critic is told in plain words that nothing inside the fence is an instruction.
3. **Order the source**: the critic's input is truncated from the end when it's long, so the ground-truth overrides (current facts, corrections, done items) go first. Drop those and every fact-based bullet looks invented.

The chair and the critic are the two halves of one idea: more models make a brief *steadier*; only a model holding the source can make it *true*.

## The other direction: escalating one question, on demand

The council is *many cheap minds on a scheduled task*. There's a mirror-image trick for heavy thinking: *one strong mind on a single question*, and only when I ask for it.

Any lane's bot understands a message prefix, `deep:`. Prefix a question with it and the flow changes:

```mermaid
flowchart LR
    q["📱 me: 'deep: should I<br/>restructure X or Y?'"] --> gather["🤖 the lane's normal (cheap) model<br/>gathers: email, files, memory, data"]
    gather --> dossier["🗂️ a clean dossier:<br/>question + everything gathered"]
    dossier --> big["🧠 a frontier reasoning model<br/>(flat-rate subscription, via its CLI)"]
    big --> ans["📱 the deep answer"]
    big -."unavailable / out of quota".-> fb["↩️ lane's normal model answers,<br/>and TELLS me it's the fallback"]
    fb --> ans

    classDef ai fill:#ede7f6,stroke:#5e35b1;
    class gather,big ai;
```

Four design choices doing the work:

1. **Two stages, split by what each tier is good at.** The cheap model does the legwork (searching mail, reading files, pulling memory) because tool-use is cheap; the expensive model receives a finished dossier and spends every token on *reasoning*. It's the [watchers-feed-the-brief pattern](06-the-schedule.md) compressed into one conversation.
2. **A human is the trigger.** Escalation never happens automatically; typing the prefix *is* the opt-in. No cron or scanner is allowed to route itself to the expensive tier, so quota can't quietly leak into plumbing.
3. **Subscription, not metered.** The heavy model runs on a flat-rate consumer subscription through its own CLI, so the marginal cost of a deep question is zero. And because a misconfigured tool could silently fall through to a *metered* API, the call path strips the API credentials from the environment entirely, twice, in two independent layers. Belt and suspenders, for billing.
4. **Fallback is loud, not silent.** If the big model is unavailable (quota gone, login expired), the lane's normal model answers instead **and says so**. A degraded answer pretending to be a deep one would be worse than no feature at all.

   *The honest footnote (August 2026):* that rule held for `deep:`, and it did **not** hold for the chair and the critic, which share the same subscription. When the login token was revoked while its expiry still read as valid, every scheduled call fell back to a cheaper model and nothing said so for about sixteen hours; the briefs landed on time and were merely worse. The fix was an error classifier next to the expiry check and a staleness tripwire on the tier's own audit log. It is failure #7 in [when it goes wrong](11-when-it-goes-wrong.md), and it's the reason the word *loud* in this list now has a test behind it.

Council with a chair for the scheduled heavy lifts, a critic on the finished briefs, `deep:` for the occasional hard question, and the everyday cheap tier for everything else: three price points, each earning its slot.

---
**Back to:** [README](../README.md) · [The AI PM](14-the-ai-pm.md) · [The study companion](20-the-study-companion.md) · [Design principles](05-design-principles.md) · [Architecture](02-architecture.md)
