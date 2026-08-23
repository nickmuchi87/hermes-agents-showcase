# Four AI Agents That Run My Life, and One That Keeps Them Alive

![The fleet's three original agents: Work, MBA, Family. A fourth, household-admin agent joined in August 2026](images/hero.png)

> How one person uses a small fleet of always-on AI agents to handle **work**, an **MBA**, **family logistics**, and the **household paperwork**: explained for people who have never touched an "agent" before.

I'm a fixed-income portfolio manager, a part-time Wharton EMBA student, and a dad who just relocated a family across the world. Three different lives, three different streams of email/calendars/documents/news, a growing pile of household paperwork, and not enough hours.

So I built the fleet: **four user-facing agents run my work, school, family, and household-admin workflows. A fifth, supervisory agent watches the fleet itself**, fixing the safe stuff on its own and asking me about the rest. Together they run about 80 scheduled jobs a day, but stay silent unless something actually needs me.

This is not a product or a clone-and-run template. It is a **field guide** to what worked, what failed, what it costs, and the guardrails that make always-on agents tolerable in real life. It is deliberately written for a **non-technical reader**. If you've heard "AI agents" and thought *"...okay but what does that actually mean in practice?"*, this is for you.

---

## The one-paragraph version

Each agent ("lane") is a long-running program that wakes up on a schedule, gathers information from my email/calendar/documents/news feeds, runs it through a large language model (the same kind of AI behind ChatGPT/Claude) with a **specific job description and memory**, and then sends me a short, human Telegram message, only when something's worth my attention. The fleet does this on its own, ~80 scheduled jobs a day, across four separate content "lanes" so my work brain, school brain, family brain, and paperwork never bleed into each other, while the fifth lane watches over the fleet.

```
   📨 emails        📅 calendars       📰 news/RSS        📑 documents
        \                |                  |                /
         \               |                  |               /
          ▼              ▼                  ▼              ▼
   ┌──────────────────────────────────────────────────────────────────────┐
   │                     FOUR AI AGENT "LANES"                              │
   │                                                                        │
   │  💼 WORK (em)      🎓 MBA (wemba)     👨‍👩‍👧 FAMILY       🧾 ADMIN (tax)    │
   │  rates, credit,    course prep,       school,          tax documents,  │
   │  ratings, press    deliverables       settling in      filed to Drive  │
   └──────────────────────────────────────────────────────────────────────┘
              ▲                   │
              │ safe auto-fixes   ▼
   ┌──────────┴──────────┐   📱 short Telegram messages,
   │ 🛟 OPS lane watches  │      only when it matters
   │ the fleet           │
   └─────────────────────┘
```

---

## Why separate agents instead of one?

Because **context is everything**, and mixing it makes the AI worse at every one of the jobs.

- My **work** agent knows it's a fixed-income portfolio manager running index funds. It cares about the benchmark curve, central-bank decisions, rating actions, and new issues. It should *never* surface my daughter's school newsletter.
- My **MBA** agent knows my Wharton courses and deliverables. It links a podcast on startup unit-economics to my entrepreneurship class.
- My **family** agent knows we just moved countries, knows the kids' schools, and tracks the settling-in list. It should never page me about bond spreads.
- My **admin** agent knows what a tax-relevant document looks like, whose return it belongs to, and where it gets filed. It never editorialises; it files.
- And the **ops** agent knows nothing about any of that: its whole world is "did every job run, is every feed fresh, what needs fixing."

Same underlying AI, five different **"job descriptions" + memories + data sources**. That separation is the whole trick.

| Lane | Role | Watches | Example output |
|------|------|---------|----------------|
| 💼 **Work** (`em`) | Fixed-income index-PM chief-of-staff | Financial press, central banks, rating agencies, bond-market feeds, research, podcasts | "Morning brief: 10y +6bp overnight; one rating action crosses an index boundary; a large new issue prices today." |
| 🎓 **MBA** (`wemba`) | EMBA study partner | Google Drive coursework, Wharton email, class calendar, Canvas | "Pre-class brief: OIDD 6360 case due Thu; a podcast this week maps to your scaling-ops paper." |
| 👨‍👩‍👧 **Family** (`family`) | Household logistics assistant | School emails + newsletters, settling-in tasks, family calendar | "School newsletter: school sports day Friday, permission slip due Wednesday. Added to your list." |
| 🧾 **Admin** (`tax`) | Household paperwork clerk | My personal inbox, for tax-relevant attachments; a Drive folder it files into | "Filed 3 documents (2 rental, 1 banking). 1 sent to review: couldn't tell whose return it belongs to." |
| 🛟 **Ops** (`ops`) | On-call SRE for the fleet | The content lanes' jobs, feeds, and services | "Repaired a torn login token at 22:00; everything else green." |

Everything reaches me the same way: **separate Telegram bots**, one per lane, and only when something's worth my attention.

![Telegram bots messaging only when it matters](images/telegram-bots.png)

### See it in action

> 📸 *Real screenshots of the bots in daily use live in [`images/screenshots/`](images/screenshots/).*

**MBA bot, the daily WEMBA brief:** deadlines, what's new in Drive, and what's worth noting, pushed each morning.

![WEMBA daily brief: pending deadlines, new Drive files, and worth-noting items](images/screenshots/mba-preclass.png)

<!-- Work-bot + family-bot shots to add next: images/screenshots/work-brief.png, images/screenshots/family-nudge.png
| Work bot, morning brief | MBA bot, brief | Family bot, school nudge |
|---|---|---|
| ![](images/screenshots/work-brief.png) | ![](images/screenshots/mba-preclass.png) | ![](images/screenshots/family-nudge.png) |
-->


---

## Where to start

The full field guide is **26 chapters**: the [complete index is in `docs/`](docs/README.md). The highlights:

| Featured chapter | Why read it |
|------------------|-------------|
| [01 · What is an agent?](docs/01-what-is-an-agent.md) | Plain-English: what an "agent" actually is, vs. a chatbot |
| [05 · Design principles](docs/05-design-principles.md) | The hard-won rules: cost control, "only ping me when it matters", failure handling |
| [08 · The fleet map](docs/08-the-fleet-map.md) | The whole system on one page: every job, every connection, and which ones ping my phone |
| [10 · What it costs](docs/10-what-it-costs.md) | The honest money page |
| [11 · When it goes wrong](docs/11-when-it-goes-wrong.md) | A gallery of real failures and how each was caught: the most honest page here |
| [21 · Evals as tripwires](docs/21-evals-as-tripwires.md) | The day all four bots went quietly wrong, and the regression suite that now guards the fleet |
| [22 · The queue that learns my taste](docs/22-the-queue-that-learns-my-taste.md) | The fleet stops guessing what I want and learns it from my own plain-word verdicts |
| [23 · The fleet by the numbers](docs/23-the-fleet-by-the-numbers.md) | A 30-day operating snapshot from the fleet's own ledgers: runs, health, incidents, cost |
| [24 · What the agents can and cannot see](docs/24-data-boundaries.md) | The data boundaries: what enters each lane, what never enters, and what leaves the server |
| [25 · The corrections loop](docs/25-the-corrections-loop.md) | Teaching the fleet to take a correction: a ledger the model can't write to, proof it obeys, and the dry run that saved the rent |
| [26 · The filing clerk](docs/26-the-filing-clerk.md) | The newest lane: a document-capture agent for household paperwork, and the nine green tests that could never fail |

### A reading path, by who you are

- **Total beginner:** [01 What is an agent](docs/01-what-is-an-agent.md) → [03 A worked example](docs/03-the-digest-pipeline.md) → [04 Memory](docs/04-memory.md) → [12 FAQ](docs/12-faq.md). Keep [13 Glossary](docs/13-glossary.md) open in a tab.
- **Want the architecture:** [02 Architecture](docs/02-architecture.md) → [08 The fleet map](docs/08-the-fleet-map.md) → [09 The ops lane](docs/09-the-ops-lane.md) → [05 Design principles](docs/05-design-principles.md).
- **Thinking of building one:** [07 How I built this](docs/07-how-i-built-this.md) (incl. a step-by-step Hermes tutorial) → [05 Design principles](docs/05-design-principles.md) → [10 What it costs](docs/10-what-it-costs.md) → [`examples/`](examples/).

---

## The honest disclaimers

- **This is a personal setup, not a product.** It's shared to *explain a way of working*, not as something to clone-and-run. Secrets, tokens, and personal data have been removed.
- **It costs real (small) money.** The agents call commercial AI APIs. The fleet itself stays cheap by design; the full, honest breakdown (and what my larger ~$300/mo AI habit actually covers) is in [what it costs](docs/10-what-it-costs.md).
- **The AI is a junior assistant, not an oracle.** It triages and drafts; I decide. Every design choice assumes it will sometimes be wrong.
- **Context stays put.** Lanes don't share personas, credentials, or raw data; only tagged, derived insights cross lanes, deliberately. The exact boundary is a table in [04 · Memory](docs/04-memory.md), the full data-flow picture (including what never enters the system) is [24 · What the agents can and cannot see](docs/24-data-boundaries.md), and the privacy trade-offs are in the [FAQ](docs/12-faq.md).

---

## The tech, named (for the curious)

Built on [Hermes Agent](https://hermes-agent.nousresearch.com) (an open agent runtime), reachable over Telegram, with a local memory service, scheduled jobs ("crons"), and a mix of language models routed by cost/quality (Claude, DeepSeek, Gemini). Everything runs on one small cloud server. You do **not** need to know any of that to read the docs above, they start from zero.

**Want a hands-on intro to Hermes itself?** This step-by-step video is a good place to start: [Hermes Agent Tutorial for Beginners, Step by Step](https://www.youtube.com/watch?v=LvWobwr0Neg).

---

## Where to go next

- 📖 **Read the field guide:** the [full 26-chapter index](docs/README.md).
- 🧪 **Run the examples:** several of the sanitized scripts in [`examples/`](examples/) run as-is, no keys or setup needed; see the [examples README](examples/README.md).
- 🛠️ **Build your own:** start with [07 · How I built this](docs/07-how-i-built-this.md).

*Questions? This was built and documented collaboratively with Claude (Anthropic). The architecture is real and in daily use.*
