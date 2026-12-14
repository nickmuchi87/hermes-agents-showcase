# Building a Personal AI Agent Fleet

![The fleet's three original agents: Work, MBA, Family. A fourth household-admin agent joined in August 2026](images/hero.png)

> **What worked, what failed, what it costs, and what I learned building five always-on AI-agent lanes for markets, an Executive MBA, family logistics, household administration, and operations.**

I’m a fixed-income portfolio manager, a part-time Wharton Executive MBA student, and a dad managing several very different streams of information and obligations at once.

Instead of building one giant assistant, I built a small fleet of **specialised agents with deliberately separate contexts**:

- 💼 **Work** — public-market research, central banks, ratings, new issues and market monitoring
- 🎓 **MBA** — coursework, deadlines, class preparation and study support
- 👨‍👩‍👧 **Family** — school, calendars, bills and household logistics
- 🧾 **Admin** — captures, classifies and files household paperwork
- 🛟 **Ops** — watches the other lanes, checks freshness and failures, auto-fixes safe mechanical problems and escalates the rest

Today the system contains **about 135 scheduled workflows across five lanes**. Most are deliberately boring scripts rather than AI calls: 17 of them run an agent loop. The goal is not maximum autonomy; it is **reliable, low-noise assistance with clear boundaries**.

This repository is not a product or a clone-and-run template. It is a **30-chapter field guide** to the architecture, costs, failures, evals, privacy boundaries, examples and operating lessons from using the system in daily life.

> **Professional-data boundary:** the work lane is a personal research system using public or personally subscribed information. It is not connected to employer inboxes, internal research, portfolio positions, client information, non-public information, order-management systems or trading systems. See [24 · What the agents can and cannot see](docs/24-data-boundaries.md).

---

## The idea in one diagram

```text
  emails       calendars       news/RSS       documents
     \             |              |              /
      \            |              |             /
       ▼            ▼              ▼            ▼
┌─────────────────────────────────────────────────────────┐
│                 FOUR CONTENT LANES                      │
│                                                         │
│  💼 WORK      🎓 MBA       👨‍👩‍👧 FAMILY      🧾 ADMIN       │
└─────────────────────────────────────────────────────────┘
                    ▲
                    │ safe auto-fixes / health signals
                    ▼
              ┌──────────────┐
              │ 🛟 OPS LANE  │
              │ watches all  │
              └──────────────┘
                    │
                    ▼
           📱 short Telegram messages
              only when useful
```

Each lane has its own job description, memory, credentials, data sources and delivery channel. **Context isolation is a feature, not an inconvenience.** A school newsletter should never appear in a market brief; a bond-spread move should never pollute family memory.

---

## What the system actually looks like

| Lane | Role | Watches | Example output |
|---|---|---|---|
| 💼 **Work** (`em`) | Public-markets research chief-of-staff | Financial press, central banks, rating agencies, bond-market feeds, research, podcasts | “Morning brief: 10y +6bp overnight; one rating action crosses an index boundary; a large new issue prices today.” |
| 🎓 **MBA** (`wemba`) | EMBA study partner | Coursework, university email, class calendar, Canvas | “Case due Thu; these new materials map to your scaling-operations paper.” |
| 👨‍👩‍👧 **Family** (`family`) | Household logistics assistant | School email, newsletters, family calendar, bills | “Sports day Friday; permission slip due Wednesday.” |
| 🧾 **Admin** (`tax`) | Household filing clerk | Personal inbox attachments and a filing destination | “Filed 3 documents; 1 sent to review because ownership was ambiguous.” |
| 🛟 **Ops** (`ops`) | On-call SRE for the fleet | Jobs, feeds, services, freshness and failures | “Repaired a torn login token; everything else green.” |

Everything reaches me through separate Telegram bots, and the system is designed to stay silent when there is nothing worth saying.

![Telegram bots messaging only when it matters](images/telegram-bots.png)

### See it in action

Real screenshots live in [`images/screenshots/`](images/screenshots/).

![WEMBA daily brief: pending deadlines, new Drive files, and worth-noting items](images/screenshots/mba-preclass.png)

---

## Results so far

The most useful numbers are not vanity metrics, so I keep **current scale** separate from the **date-stamped operating snapshot**.

### Current scale — December 2026

- **134 scheduled workflows** across five lanes (work 47, MBA 33, family 20, admin 4, ops 30), plus about 35 plain system-timer helpers
- **17 of the 134 run an agent loop**; the other 117 are scripts
- Four content lanes + one supervisory ops lane
- A 30-chapter public field guide
- Regression tests, property tests, corrections ledgers, freshness checks and lane audits around the model calls
- About 800 commits to the fleet's own repository since late August, a little over 300 of them deliberate deploys

In August this list said 80+ workflows. The growth since is mostly not AI; [30 · Boring on purpose](docs/30-boring-on-purpose.md) is the account of it.

### Measured 30-day snapshot — ending 12 July 2026

At the time of the measured snapshot, the fleet was smaller: **62 scheduled jobs**. That month:

| Metric | Measured result |
|---|---:|
| Scheduled jobs | **62** |
| Scheduled executions | **~266/day** (~8,000 over 30 days) |
| Jobs calling an LLM | **10 (16%)** |
| Pure-script jobs | **52 (84%)** |
| Latest run successful | **61/62**; the remaining job had not reached its first scheduled fire |
| Escalations opened | **60** |
| Escalations closed | **56** |
| API-account spend | **~$85 / 30 days*** |
| Labelled regression evals | **27** |

\*The API account also supported a few unrelated experiments, so this is an **upper bound**, not a clean fleet-only cost number.

The full methodology and the metrics I still *do not* measure are in [23 · The fleet by the numbers](docs/23-the-fleet-by-the-numbers.md).

### The counter-intuitive result

**Most of a useful “AI agent system” should not be AI.**

In the measured snapshot, **84% of scheduled jobs were deterministic software**. Scripts poll feeds, compare timestamps, reconcile ledgers, move files and check health. LLMs are reserved for tasks where language understanding, synthesis or judgment actually adds value.

That design is cheaper, easier to test and easier to trust.

---

## What worked

A few patterns have held up particularly well:

1. **Specialise the contexts.** One large assistant accumulates irrelevant context; narrow lanes stay legible.
2. **Use deterministic software for plumbing.** Polling, filing, timestamps and invariants do not need an LLM.
3. **Make silence the default.** A successful run with nothing useful to say should send nothing.
4. **Treat the model as a junior assistant.** It can triage, synthesise and draft; consequential decisions still belong to a human.
5. **Separate orchestration from intelligence.** The fleet mostly runs on a boring clock. The intelligence lives inside individual jobs.
6. **Monitor freshness, not just exit codes.** A pipeline can return `success` while quietly serving stale or incomplete information.

---

## What failed

The failures taught me more than the successful demos. Among them:

- an agent confidently invented a tool that did not exist
- a workflow “succeeded” repeatedly while producing useless output
- a fallback model had a smaller context window and broke an end-of-day flow
- concurrent processes corrupted shared authentication state
- stale data and fuzzy matching produced false confidence even though jobs returned successful exit codes
- a privacy scrubber was imported but not actually called on one execution path
- persistent memory was overwritten by another process
- an LMS sync silently went stale for days

Those failures changed the architecture. The project gradually became less about making models smarter and more about building **evals, explicit data boundaries, freshness checks, corrections, deterministic guardrails and safe recovery around them**.

Read [11 · When it goes wrong](docs/11-when-it-goes-wrong.md), [21 · Evals as tripwires](docs/21-evals-as-tripwires.md) and [25 · The corrections loop](docs/25-the-corrections-loop.md).

---

## The lesson I would keep

> **“The job ran successfully” does not mean “the system was right.”**

The hardest part of living with agents is not getting them to produce an answer. It is knowing when they are stale, silently wrong, over-confident or operating outside the boundary you intended.

That is why the fleet now includes labelled regression evals, source checks, completion ledgers, freshness monitoring, lane audits, corrections that the model cannot rewrite, and an ops lane whose job is simply to watch the rest.

The most valuable agent is often the boring one watching the clever ones.

---

## Where to start

The full guide is **30 chapters**. The [complete index is in `docs/`](docs/README.md).

| Featured chapter | Why read it |
|---|---|
| [01 · What is an agent?](docs/01-what-is-an-agent.md) | Plain-English explanation of an agent vs. a chatbot |
| [05 · Design principles](docs/05-design-principles.md) | Cost control, silence-by-default and failure handling |
| [06 · The schedule](docs/06-the-schedule.md) | The live job map and orchestration |
| [08 · The fleet map](docs/08-the-fleet-map.md) | The whole architecture at a glance |
| [10 · What it costs](docs/10-what-it-costs.md) | The honest money page |
| [11 · When it goes wrong](docs/11-when-it-goes-wrong.md) | Real failures and how they were caught |
| [21 · Evals as tripwires](docs/21-evals-as-tripwires.md) | Why successful exit codes were not enough |
| [22 · The queue that learns my taste](docs/22-the-queue-that-learns-my-taste.md) | Explicit human feedback instead of guessing preferences |
| [23 · The fleet by the numbers](docs/23-the-fleet-by-the-numbers.md) | Date-stamped operating metrics |
| [24 · What the agents can and cannot see](docs/24-data-boundaries.md) | Data and professional boundaries |
| [25 · The corrections loop](docs/25-the-corrections-loop.md) | Corrections the model cannot silently rewrite |
| [26 · The filing clerk](docs/26-the-filing-clerk.md) | The admin lane and its testing lessons |
| [27 · Proof, not promises](docs/27-proof-not-promises.md) | Tasks that close themselves on real evidence, and the false close that taught the fleet what evidence is |
| [28 · The door](docs/28-the-door.md) | A task has to earn its place on the list |
| [29 · From nudging to doing](docs/29-from-nudging-to-doing.md) | The first time the fleet acts for me: one approved reply or calendar entry at a time |
| [30 · Boring on purpose](docs/30-boring-on-purpose.md) | How the fleet doubled in size and got quieter |

### Suggested reading paths

- **New to agents:** [01](docs/01-what-is-an-agent.md) → [03](docs/03-the-digest-pipeline.md) → [04](docs/04-memory.md) → [12](docs/12-faq.md)
- **Interested in architecture:** [02](docs/02-architecture.md) → [08](docs/08-the-fleet-map.md) → [09](docs/09-the-ops-lane.md) → [05](docs/05-design-principles.md)
- **Thinking of building one:** [07](docs/07-how-i-built-this.md) → [05](docs/05-design-principles.md) → [10](docs/10-what-it-costs.md) → [`examples/`](examples/)

---

## Honest disclaimers

- **This is a personal setup, not a product.** It is shared to explain a way of working, not as something to clone and trust blindly. Secrets, tokens and personal data have been removed.
- **It costs real money.** The agents call commercial AI APIs. Cost is controlled by keeping most plumbing deterministic and routing models deliberately; see [10 · What it costs](docs/10-what-it-costs.md).
- **The AI is not an oracle.** Every design choice assumes it will occasionally be wrong. Since December 2026 the family lane can send a reply or add a calendar entry, but only the exact one a person has read and approved; see [29 · From nudging to doing](docs/29-from-nudging-to-doing.md).
- **Context stays put.** Lanes do not casually share personas, credentials or raw data. Cross-lane sharing is deliberate and limited; see [04 · Memory](docs/04-memory.md) and [24 · Data boundaries](docs/24-data-boundaries.md).
- **The measurements are intentionally imperfect.** Where the fleet does not track something, the docs say so instead of manufacturing a number.

---

## Technology

Built on [Hermes Agent](https://hermes-agent.nousresearch.com), with Telegram delivery, local memory, scheduled jobs and a mix of language models routed by cost and task. The fleet runs on a small cloud server.

Several sanitised excerpts of the real implementation are in [`examples/`](examples/), and some run without credentials or setup.

---

## Where to go next

- 📖 [Read the full 30-chapter field guide](docs/README.md)
- 🧪 [Explore the sanitised examples](examples/README.md)
- 🛠️ [Read how I built it](docs/07-how-i-built-this.md)
- 🔒 [Review the data boundaries](docs/24-data-boundaries.md)

*Built and documented collaboratively with Claude (Anthropic). The architecture described here is real and used in daily life.*
