# 16 · The chief-of-staff: from "what's due" to "did you do it?"

The three lanes [brief me](06-the-schedule.md) on what's coming. But a brief that names a deadline and then forgets about it is just a louder calendar. The newest layer is a **chief-of-staff**: it pulls tasks out of the firehose, then actually checks whether each one *got done*, and only nudges me on the ones that didn't. It runs on the **MBA** and **family** lanes, off the same engine.

> **It tracks follow-through, not just deadlines.** The hard part isn't listing what's due, it's noticing what quietly *didn't* happen.

> **December 2026:** two parts of this chapter were rebuilt after they failed in practice. What may *enter* the list is now [28 · The door](28-the-door.md), and what counts as *evidence* is now [27 · Proof, not promises](27-proof-not-promises.md). Read this chapter for the idea and those two for how it works today.

## Where the tasks come from

A cheap model turns messy inputs into structured tasks (a title, a due date, which lane owns it), and de-duplicates so the same deadline arriving in two emails doesn't become two tasks.

| Lane | Task sources |
|------|--------------|
| 🎓 **MBA** | course deliverables (from the Drive coursework scan) + Wharton email ("submit the case by Thursday") |
| 👨‍👩‍👧 **Family** | school emails + settling-in to-dos |

## The part that's actually different: looking for evidence

Most reminder apps make *you* tick the box. This one goes looking for proof that the thing happened.

```mermaid
flowchart TB
    t["📋 a task<br/>(title + due date)"] --> watch
    subgraph watch["look for evidence it got done"]
        direction TB
        e1["📂 Drive activity<br/>was the deliverable file edited / uploaded?"]
        e2["✉️ email thread<br/>was there a reply / confirmation?"]
    end
    watch --> q{evidence<br/>found?}
    q -->|yes| done["✅ mark done, quietly"]
    q -->|"no, and due soon"| nudge["📱 nudge me"]

    classDef ai fill:#ede7f6,stroke:#5e35b1;
    class watch ai;
```

- **Drive activity:** if the deliverable's file shows edits or an upload around its due date, that's strong evidence it's handled.
- **An email thread:** a reply or confirmation on the relevant thread counts too.
- **Otherwise** it stays open, and the nudge gets more insistent as the deadline approaches.

## A task's life

```
extracted ──▶ open ──▶ (evidence found)  ──▶ ✅ done, no ping
                  └──▶ (deadline near,   ──▶ 📱 "did you finish X?"
                        no evidence)
```

A daily **📋 TASKS** block lands in the lane's push. I can also close anything by hand, just reply `done: <task>`. And tasks that linger forever get capped and closed so the list doesn't slowly rot into noise.

## The guardrails

- **Evidence is a heuristic, not proof.** Editing the wrong file, or a confirmation that never got emailed, can fool it, so I can always correct it, and "did you finish X?" is phrased as a question, not an accusation.
- **One engine, two lanes.** The task ledger is lane-agnostic; the MBA and family lanes plug in their own sources behind the same interface. Same code, well tested, two very different jobs.
- **It proposes, I confirm.** Like everywhere else in the fleet, the agent surfaces; the human decides what's really done.

## The keep-me-honest upgrade (July 2026)

The engine recently grew a second job: tracking not just *tasks* but **obligations**, the slow-moving promises that don't live in any inbox. Money owed to us and by us, forms that have to be filed, follow-ups I said I'd make. Three pieces:

- **An obligations ledger.** A small knowledge base of standing obligations with due dates, checked daily. Most entries start life extracted from email or newsletters; I can add one by just telling the bot.
- **A "due / owed" block in the morning brief.** Quiet when nothing is close; specific when something is.
- **A twice-daily urgent interrupt.** One check around midday and one in the evening (`cos_urgent` on the [schedule](06-the-schedule.md)) that is *only* allowed to ping if something is about to fall due. Silence is the default; urgency is the exception it has to earn.

And on the evidence side, the MBA lane added a mirror-image trick: a nightly job **mines my own sent mail for promises I made** ("I'll send the deck by Friday"), and puts them in the ledger as things *I* owe. The chief of staff stopped being just a deadline tracker and became the thing that keeps me honest in both directions.

This is the natural next step after the [schedule](06-the-schedule.md) and the [design principles](05-design-principles.md): not just *"here's what's coming"*, but *"here's what's slipping."*

---
**Back to:** [README](../README.md) · [The schedule](06-the-schedule.md) · [Design principles](05-design-principles.md) · [The fleet map](08-the-fleet-map.md)
