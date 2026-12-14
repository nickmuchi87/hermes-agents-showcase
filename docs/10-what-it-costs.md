# 10 · What it actually costs

Most write-ups of "my AI setup" are coy about money. Here's the honest version, with the important distinction up front:

> **The fleet itself is cheap: a single small server plus a modest API bill.** My *total* AI + infrastructure spend is about **$300/month**, but that's my whole habit across many projects, not this fleet. Don't let one number mislead you in either direction.
>
> **Updated August 2026:** for a few weeks in July the fleet's own API bill was *not* modest, it had quietly tripled, and the fix was a one-line model swap. That story is below, because a money page that only shows the good months isn't an honest one.

## The fleet's own cost

| Line item | Rough cost | Why it's small |
|-----------|-----------|----------------|
| The server | **~$5-8 / month** | One small VPS runs all five lanes, the memory service, and the scheduler. |
| Fleet API calls | **~$90 / month** (measured August 2026, from the fleet's own token ledger; it was ~$275 in July, see below) | Most jobs are **no-agent** (pure scripts, $0, or a cheap model call). Only about fifteen of the ~80 daily jobs run a full agent loop, and those use cheap-first routing. |
| The heavy podcast digest | **$0 incremental** | It runs on my laptop under a flat-rate AI subscription I already pay for; the cloud server only runs it as a weekend fallback. |

Three design choices keep the fleet's API bill under a hundred dollars, not several hundred:

1. **No-agent by default.** Roughly four in five of the daily jobs never run an agent loop at all (by December 2026 it was 117 of 134). Watchers, archivers, audits, and counters are deterministic code. The LLM is reserved for the genuinely hard part: reading messy input and judging what matters. (See [design principles](05-design-principles.md).)
2. **Cheap-first routing.** Bulk work goes to a fast cheap model; only the few jobs that need real reasoning (the morning brief, the weekly synthesis) get a flagship. ([Architecture: the model router](02-architecture.md).)
3. **One flagship call where it counts.** Five free watchers gather data first, so the one paid morning-brief call reads everything at once instead of paying for five separate AI passes. ([The fleet map](08-the-fleet-map.md).)

## The month the bill tripled, and the one-line fix

In July the fleet's token ledger showed a number I didn't like: **about $63 a week, call it $275 a month**, on metered model calls alone. Three things had compounded:

- The fleet had grown (more watchers, longer briefs, a critic re-reading briefs against their sources).
- The traffic is **99% input**: 145 million tokens a week in, under a million out. Agents that read a lot and write a little are priced on the reading.
- The fleet's default model had been set, a month earlier, to a large flagship whose cheapest endpoint was three times the price per token of its own newer sibling, and whose *other* endpoints were up to twelve times.

The fix took one line. The newer, smaller sibling of the same model family **benchmarks higher** on the public intelligence, coding and agentic indices *and* costs about a third per token. The fleet's default model lives in one managed config string that every lane inherits, so the swap was an edit to that string. Measured the following week: **$20 a week, about $89 a month.** Same jobs, same output quality or better.

```mermaid
flowchart LR
    a["July: ~$275 / mo<br/>flagship default<br/>99% input tokens"] -->|"one config line"| b["August: ~$89 / mo<br/>newer, smaller sibling<br/>scores higher, costs a third"]
    classDef bad fill:#ffebee,stroke:#c62828;
    classDef good fill:#e8f5e9,stroke:#2e7d32;
    class a bad; class b good;
```

Two lessons worth more than the $186 a month:

1. **Measure the fleet's own ledger, not the provider's invoice.** The invoice is one number for a shared account; the fleet's run ledger knows which job spent what, and that's what made "99% input" visible. Without it the instinct would have been to trim output length, which was never the problem.
2. **A fleet-wide default is a single point of spend.** One string drove 98% of all calls. That's wonderful when you swap it for something cheaper and better, and it's exactly why it needs a tripwire: the weekly `model_price_watch` job now exists so a provider repricing, or a model quietly deprecating, shows up on the phone instead of on the bill. (One sharp edge from the swap is in the [failure gallery](11-when-it-goes-wrong.md): the scheduler's drift guard, which protects jobs from an unintended model change, will *silently skip* a job if the fleet default is renamed carelessly. The fix was a comment above the line that says do not delete this.)

## So where does the ~$300/month go?

Almost all of it is **everything else**, not this fleet:

```mermaid
flowchart TB
    total["💳 ~$300 / month<br/>total AI + infra habit"]
    total --> sub["🧠 Flat-rate AI subscription<br/>(the biggest single line)<br/>also powers the laptop digest at '$0 incremental'"]
    total --> other["📊 Other projects<br/>research dashboards, other VPSes,<br/>experiments, one-off API usage"]
    total --> fleet["🤖 THIS fleet<br/>small server + ~$90 API<br/>= about a third"]

    classDef big fill:#fff3e0,stroke:#e65100;
    classDef small fill:#e8f5e9,stroke:#2e7d32;
    class sub,other big;
    class fleet small;
```

- **The flat-rate AI subscription** is the largest single line. It's a sunk cost I'd pay regardless, and it's *why* the podcast digest is "$0 incremental": the laptop does that heavy work under the subscription instead of metered API.
- **Other projects** (research dashboards, separate servers, experiments) make up most of the rest. They have nothing to do with the agent fleet.
- **This fleet** is now about a third of the total; in July, before the swap, it was most of it.

## The honest takeaway

If you're wondering *"could I afford something like this?"*: the **fleet** is genuinely a few dollars of server plus under a hundred dollars of API a month, and it was tens of dollars before it grew to eighty jobs. The scary-sounding **$300** is what happens when you run a dozen AI side-projects at once, not what this particular system costs. And the July episode is the honest caveat: **a fleet that runs itself can also spend by itself**, so the cost ledger is not optional furniture, it's the thing that caught a tripling that no alert was watching for.

And the discipline that keeps the fleet cheap is the same discipline worth having for the whole habit: **log what each job actually does, and only pay the AI for judgment, not plumbing.** One early job quietly burned ~$15/month calling the AI every 30 minutes to report "nothing." Finding those is ongoing. ([The cautionary tale](05-design-principles.md).)

---
**Next:** [11 · When it goes wrong →](11-when-it-goes-wrong.md)

**Back to:** [README](../README.md) · [Design principles](05-design-principles.md) · [Architecture](02-architecture.md)
