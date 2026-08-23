# 6 · The schedule: every job, and how they connect

This is the part people find most surprising: there's no "AI deciding what to do next." The fleet runs on a **boring, deterministic schedule**: about **80 jobs a day** across five lanes (four content lanes, plus an ops lane that watches the fleet). Each job has a fixed time, a fixed task, and a fixed delivery target. The intelligence is *inside* each job; the orchestration is just a clock.

Two kinds of job (recap from [architecture](02-architecture.md)):
- 🧠 **agent** job, invokes the AI to read + judge + write.
- ⚙️ **no-agent** job, a script: deterministic plumbing, or a script that makes its own direct model calls without an agent loop (a few of these run a whole panel of models; they are still "scripts" in the scheduler's eyes). Most jobs are these.

And three **delivery targets**:
- 📱 `telegram`, sends me a message on that lane's bot.
- 🔄 `origin`, delivers to that lane's own channel *when the job has something to say* (so the daily briefs surface, but a watcher that found nothing stays quiet).
- 🗃️ `local`, writes data/files other jobs consume; I'm never pinged.

> All times below are **UTC**. My local morning is ~20:30 UTC, so the morning cluster of jobs fires ~20:20-21:50 UTC and the evening/EOD wraps land around 09:00-11:00 UTC.

---

## 💼 WORK lane (`em`), 27 jobs

The busiest lane. Notice the **pattern**: cheap no-agent "watcher" scripts run *first* and write data locally; then the AI morning brief runs and reads everything they gathered. Since August 2026 the evening has the same shape in miniature: three cheap scans land in the hour before the end-of-day wrap, so the wrap reads the regional session that just closed rather than guessing at it.

| Time (UTC) | Job | Type | Delivers | What it does |
|-----------|-----|------|----------|--------------|
| 20:25 | `competitor_watch` | ⚙️ | local | What peer fund managers published overnight → file |
| 20:28 | `index_event_monitor` | ⚙️ | local | News on a major bond-index inclusion event (timeline, constituents, flows) → file |
| 20:30 | `policy_commentary` | ⚙️ | local | Think-tank / policy RSS → file |
| 20:30 | `arxiv_research` | ⚙️ | local | Scans new research papers (arXiv/OpenAlex) → file |
| 20:40 | `press_scan_am` | ⚙️ | local | Morning financial-press scan → file |
| 20:45 | `em_email_digest` | 🧠 | 📱 | Triages the work inbox → digest |
| 20:50 | `rating_watcher` | ⚙️ | local | Rating-agency actions → file |
| 20:55 | `x_brief_am` | ⚙️ | local | Regional market scan of X/Twitter via a search-capable model → file |
| 20:55 | `em_digest_publish` | ⚙️ | local | Assembles the day's digest → feed |
| 21:00 | `kanban_digest` | ⚙️ | 📱 | Digest of my task-board state |
| **21:15** | **`em_morning_brief`** | 🧠 | 📱 | **Reads ALL the watchers + memory, writes the brief** |
| 21:30 | `em_brief_archive` | ⚙️ | local | Saves the brief to memory (for tomorrow's diff) |
| 21:40 | `brief_coverage_check` | ⚙️ | local | Did the brief actually use every feed it was handed? Logs the gaps |
| 21:45 | `vault_daily_snapshot` | ⚙️ | local | Snapshots the day's data vault |
| 21:50 | `agentmemory_ingest` | ⚙️ | local | Ingests the day's outputs into the memory service |
| 01:10, 08:10 | `regional_headline_scan` | 🧠 | 📱 | Seven-country sweep of central-bank, political and sovereign headlines in the region; silent unless something is new |
| 08:00 | `x_brief_pm` | ⚙️ | local | The evening twin of `x_brief_am`: what credible accounts said during the regional session → file |
| 08:00 | `podcast_queue_sync` | ⚙️ | 📱 | Syncs the shared podcast listen-queue + my ratings |
| 08:20 | `press_scan_pm` | ⚙️ | local | Evening financial-press scan → file |
| **09:00** | **`em_eod_nudge`** | 🧠 | 📱 | **End-of-day wrap: what moved (home market and region), what needs me tomorrow** |
| 01:15 | `em_eod_archive` | ⚙️ | local | Saves the EOD wrap to memory |
| 12:00 (Sun/Wed/Fri) | `podcast_weekly_synthesis` | ⚙️ | 📱 | Cross-episode podcast synthesis → a 2-min read |
| 12:00 (15th) | `etf_review_monthly` | 🧠 | 📱 | Monthly read of a competitor's fund range: launches, fee changes, flows |
| 22:00 (Sat) | `news_weekly_review` | 🧠 | 📱 | Weekly review of the week's market/news coverage |
| 22:00 (Sun) | `dashboard_monitor` | ⚙️ | 📱 | Checks a personal dashboard is up and healthy |
| 03:55 | `em_lane_audit` | ⚙️ | local | Self-check: did everything run? |
| 04:30 | `skills_drift_audit` | ⚙️ | 📱 | Flags if any agent skill has gone stale |

**Also on the clock, outside the main scheduler:** a few work helpers run from the plain system crontab, because they need no agent and no lane state:

| When (UTC) | Helper | What it does |
|-----------|--------|--------------|
| daily 20:00 | `coupon_prealert` | Looks a few business days ahead for bond coupon payments in the funds' universe and quotes them per 100 face; a Sunday refresh (19:25) rebuilds its reference data |
| daily 20:35 | `results_credit_watch` | During reporting season: company results → one-line credit read-throughs for the brief |
| daily 21:00 | `brief_prefetch` | Fetches the market snapshot, yield curves and calendar into one file ten minutes before the brief, so the brief's one AI call never waits on a slow feed |

**The connection:** a stack of cheap watchers (20:25→21:00) feed the **21:15 morning brief**, which is archived (21:30) so that *tomorrow's* brief can open with "here's what changed since yesterday." That archive is also what the diff logic and on-demand corpus queries read. One AI call a morning; everything around it is free plumbing. The evening mirrors it at smaller scale: `x_brief_pm` (08:00), `regional_headline_scan` (08:10) and `press_scan_pm` (08:20) land in the hour before the **09:00 EOD wrap**, which renders the region's closing yield curves as a mandatory block. (That block used to be optional, and for eight weeks the evening X scan behind it was switched off while the wrap silently skipped the section; the fix was to make the section mandatory *and* to make the wrap say out loud when a feed is missing. A skipped section hides an outage; a disclosed one reports it.)

```mermaid
flowchart LR
    w1[x_brief_am] & w2[rating_watcher] & w3[policy_commentary] & w4[press_scan_am] & w5[em_email_digest] & w6[arxiv_research] & w7[competitor_watch] & w8[index_event_monitor] --> brief[🧠 21:15 MORNING BRIEF]
    mem[(🧠 yesterday's<br/>brief in memory)] --> brief
    brief --> phone[📱 sent to me]
    brief --> arch[21:30 archive → memory]
    arch -.tomorrow's diff.-> mem
    e1[x_brief_pm 08:00] & e2[regional_headline_scan 08:10] & e3[press_scan_pm 08:20] --> eod[🧠 09:00 EOD WRAP<br/>+ regional curves block]
    eod --> phone
```

---

## 🎓 MBA lane (`wemba`), 25 jobs

Mostly quiet plumbing into memory, with a cluster of AI jobs that turn coursework into study help, plus a set of guardrail checks (evals, ledger invariants, Canvas reconciliation) that keep the data honest.

| Time (UTC) | Job | Type | Delivers | What it does |
|-----------|-----|------|----------|--------------|
| every 15 min | `canvas_catchup` | ⚙️ | 📱 | Quick poll between full reconciles, so a fresh submission is ticked off in minutes |
| every 30 min | `drive_watch` | ⚙️ | origin | Watches Google Drive for new coursework |
| every 30 min | `preclass_brief` | ⚙️ | origin | If a class is imminent, preps a brief |
| hourly | `canvas_health` | ⚙️ | 📱 | Watches the Canvas pipeline itself; alerts if polling breaks |
| every 3h | `canvas_truth` | ⚙️ | 📱 | Reconciles course data against Canvas (the source of truth) |
| every 3h | `email_close` | ⚙️ | 📱 | Closes ledger items when email shows they got done |
| every 6h | `canvas_heartbeat` | ⚙️ | local | Checks the Canvas session/data is still fresh |
| 20:00 | `assignment_reconcile` | ⚙️ | 📱 | Reconciles assignments vs. evidence they got done |
| 20:30 | `daily_wemba_brief` | 🧠 | origin | Daily study brief: deadlines, new materials, university email |
| 20:30 | `commitments` | ⚙️ | local | Mines my sent mail for promises I made → the brief's "you owe" block |
| 21:00 | `chief_of_staff` | ⚙️ | origin | Tracks deadlines *and* follow-through (morning pass) |
| 21:00 | `calendar_sync` | ⚙️ | origin | Keeps the class calendar in sync |
| 21:15 | `prof_email_radar` | 🧠 | origin | Scans course/professor email for what needs action |
| 06:00 (Wed) | `study_group_sync` | 🧠 | origin | Mid-week pass over one course's study-group thread: who owes what, before the session |
| 09:00 | `chief_of_staff_eod` | ⚙️ | origin | Chief-of-staff evening pass (catches the US day) |
| 09:00 (Mon/Thu) | `preclass_pack` | 🧠 | 📱 | Deeper pre-class prep pack before class days |
| 11:00 | `wemba_eod_nudge` | 🧠 | local | End-of-day: tomorrow's prep |
| 10:00 (Sun) | `matcher_eval` | ⚙️ | 📱 | Runs the labeled matching-eval regression suite |
| 10:30 (Sun) | `ledger_invariants` | ⚙️ | 📱 | Checks the completion-ledger invariants still hold |
| **22:00 (Sun)** | **`weekly_synthesis`** | ⚙️ | origin | A model panel writes the week's citation-checked course notes; a stronger model chairs the panel against the sources |
| 22:00 (Sun) | `load_forecast` | 🧠 | origin | Forecasts the coming week's coursework load |
| 22:00 (Sun) | `canvas_cadence_report` | ⚙️ | 📱 | Weekly Canvas coverage/cadence report |
| **23:30 (Sun)** | **`podcast_course_bridge`** | ⚙️ | 📱 | **Links the week's coursework to recent podcast themes** |
| once a year (before the clocks change) | `dst_cron_sweep` | ⚙️ | 📱 | Lists every clock-sensitive job that must shift for daylight-saving, so the rebase is a checklist, not a memory test |
| 03:55 | `wemba_lane_audit` | ⚙️ | local | Self-check |

**The completion loop got faster (July 2026):** Canvas used to be reconciled once a day, so an assignment submitted in the morning could sit "open" until the next day's poll and earn a needless nag. Now `canvas_truth` runs every 3 hours, `canvas_catchup` sweeps every 15 minutes for fresh submissions, `email_close` closes items the moment email shows they got done, and `canvas_health` watches the pipeline itself. Same ledger, four small guards, and the "did you finish X?" question is now asked only when the answer might genuinely be no.

**The cross-lane connection (the elegant bit):** the Sunday `weekly_synthesis` (22:00) writes the week's course themes to memory. Ninety minutes later, `podcast_course_bridge` (23:30) reads *both* those course themes **and** the work lane's podcast insights, finds overlaps (e.g. a startup podcast that maps to my entrepreneurship paper), and messages me. **Two lanes collaborating through shared memory**: see [memory](04-memory.md).

```mermaid
flowchart LR
    work[💼 Work lane's podcast<br/>digest → memory<br/>tag: startup-ai] --> bridge
    synth[🎓 22:00 Sun weekly_synthesis<br/>course themes → memory] --> bridge[🎓 23:30 Sun podcast_course_bridge]
    bridge --> phone[📱 'This week's Costco episode<br/>maps to your moats paper']
```

---

## 👨‍👩‍👧 FAMILY lane (`family`), 14 jobs

The most time-sensitive lane. The international move has *happened* (we're settled in the new country), so the lane's centre of gravity has shifted from "find a house, book the flights" to school life, bills and settling in, and it still polls frequently during waking hours.

| Time (UTC) | Job | Type | Delivers | What it does |
|-----------|-----|------|----------|--------------|
| :00,:30 (waking hrs) | `family_imminent` | ⚙️ | 📱 | Imminent family-calendar events → pings |
| :15 (waking hrs) | `relocation_emails` | ⚙️ | 📱 | Move / settling-in email (lease, utilities, school admin) → pings |
| 08:00, 11:00, 14:00, 17:00 | `inbox_sweep` | 🧠 | 📱 | Four daytime passes over household email for bills, notices and anything with a due date; money is never allowed to go stale |
| 19:30 (Mon-Fri) | `commute_check` | 🧠 | origin | Before the school run: disruptions on the route |
| 20:00 | `chief_of_staff` | ⚙️ | local | Pulls tasks + checks follow-through (before the brief) |
| 20:30 | `daily_family_brief` | ⚙️ | origin | Morning family brief: today's events + actions; a second model re-reads it against its sources before it ships |
| 20:45 | `family_brief_archive` | ⚙️ | local | Saves the brief to memory |
| 21:00 | `family_advisor` | ⚙️ | 📱 | Proactive advisor pass: guidance + flags across the household |
| 21:00 | `notion_sync` | ⚙️ | local | Mirrors the settling-in task board to a shared workspace page |
| 02:00, 08:00 | `cos_urgent` | ⚙️ | 📱 | Midday + evening obligations check; pings only if something is about to fall due |
| 20:30 (1st of month) | `bill_reconciliation` | ⚙️ | 📱 | Monthly: every bill the lane knows about vs. evidence it was paid |
| 20:30 (Sun) | `family_insights_digest` | ⚙️ | 📱 | Weekly digest of what the lane has learned |
| 21:30 (Sun) | `relocation_sweep` | ⚙️ | 📱 | Weekly settling-in checklist sweep |
| 03:55 | `family_lane_audit` | ⚙️ | local | Self-check |

**Also on the clock, outside the main scheduler:** a set of school helpers run as plain system timers rather than lane cron jobs, same fleet, different clock:

| When (UTC) | Helper | What it does |
|-----------|--------|--------------|
| daily 19:30 | `wall_calendar_sync` | Pushes the family calendar to a wall display in the kitchen (bins, school days, who's where); a nightly liveness check (22:30) confirms the display is still drawing it |
| daily 21:00 | `school_calendar_watch` | Watches the school's public calendar; enriches vague entries from the newsletter archive |
| daily 22:45 | `newsletter_engine` | Reads new school newsletters → tasks for the chief of staff + a searchable archive |
| Sun 08:00 | `week_ahead` | One unified "family week ahead" digest, school + calendar + obligations |
| Thu 07:00 | `local_events` | Community/council events digest, filtered to the kids' ages |
| every 30 min | `school_email_alerter` | School email → the family chat, fast |
| each morning | `school_portal_check` | Runs on a home machine (the portal needs a real browser); posts the day's school notices |

**The connection:** the daily brief (20:30) gives the calm overview, preceded by a chief-of-staff pass (20:00) that reconciles the task ledger first; the frequent pollers (`family_imminent`, `relocation_emails`, `school_email_alerter`) handle anything urgent *between* briefs; `family_advisor` adds a proactive nudge; `inbox_sweep` makes four daytime passes for bills and notices; and `cos_urgent` is the only other job allowed to interrupt mid-day, strictly for obligations about to fall due. (One rule was added in August after a bill slipped: the ask-budget that stops the lane nagging about ancient tasks does **not** apply to money. A bill keeps being asked about, every few days, until it is closed. The story is in [11 · When it goes wrong](11-when-it-goes-wrong.md).) The rental-hunt jobs that ran before the move are paused, not deleted: the house hunt succeeded, so that machinery earned its retirement.

---

## 🧾 ADMIN lane (`tax`), 1 job

The newest and smallest lane (August 2026): a filing clerk for household paperwork. One job, once a day, no agent loop; it gets its own chapter, [26 · The filing clerk](26-the-filing-clerk.md).

| Time (UTC) | Job | Type | Delivers | What it does |
|-----------|-----|------|----------|--------------|
| 20:20 | `tax_daily_sweep` | ⚙️ | 📱 | Sweeps the last few days of personal email for tax-relevant attachments; extracts, redacts, classifies, files each one to the right Drive folder; writes a ledger row; pings only with a count and anything it could not place |

**The connection:** it is deliberately an island. It reads one mailbox, writes one Drive folder and one ledger, and shares nothing with the other lanes. Its one two-way link is me: the ping tells me what was filed and what went to review, and the review queue is how a misfiled document gets corrected.

---

## 🛟 OPS lane (`ops`), 15 jobs

The supervisory lane. It produces no "content"; it watches the work, MBA and family lanes and keeps the fleet honest (the admin lane is not yet under its watch, see [09](09-the-ops-lane.md)). It gets its own chapter, [09 · The ops lane](09-the-ops-lane.md), but here it is on the same clock:

| Time (UTC) | Job | Type | Delivers | What it does |
|-----------|-----|------|----------|--------------|
| hourly | `self_heal_watchdog` | ⚙️ | 📱 | Fixes safe/reversible failures on its own, escalates the rest |
| hourly | `runledger_sweep` | ⚙️ | local | Sweeps every job's run record into one ledger (the fleet's flight recorder) |
| every 30 min | `remediation_triage` | ⚙️ | local | Triages any errored jobs across all lanes |
| every 6h | `observer_digest` | ⚙️ | 📱 | Rolling digest of fleet activity |
| 08:00, 20:00 | `fleet_health` | ⚙️ | 📱 | The twice-daily readiness board (SITREP) |
| 19:45 | `remediation_brain_shadow` | 🧠 | local | Shadow-mode "brain": drafts fixes, changes nothing |
| 20:05 | `remediation_propose` | ⚙️ | 📱 | Surfaces the drafted fixes for my approval |
| 20:15 | `cost_tracker` | ⚙️ | 📱 | Tracks daily model/API spend |
| 20:20 | `contract_checks` | ⚙️ | 📱 | Checks cross-job contracts: feeds fresh, formats intact, invariants hold |
| 20:35 | `morning_ops_digest` | ⚙️ | 📱 | Overnight fleet status, before the content briefs |
| 14:45 | `starmap_bridge` | ⚙️ | local | Bridges the fleet skill-graph into memory |
| 20:45 (Sun) | `agentmemory_insights_digest` | ⚙️ | 📱 | Weekly digest of memory-service insights |
| 14:00 (Sun) | `bak_rotation` | ⚙️ | 📱 | Rotates backups |
| 20:40 (Sun) | `weekly_feedback_review` | ⚙️ | 📱 | Reviews the week's 👍/👎 reply verdicts on fleet output and proposes tweaks |
| 20:00 (Mon) | `model_price_watch` | ⚙️ | 📱 | Weekly watch on model prices/availability |

**The connection:** `remediation_brain_shadow` (19:45) drafts proposed fixes, `remediation_propose` (20:05) surfaces them for a yes/no, and `morning_ops_digest` (20:35) lands the overnight verdict *before* the content briefs fire, so if the fleet broke overnight, I know before I read anything it produced.

---

## How it all delivers: Telegram bots, one per lane

Every "📱" above lands in Telegram, but through **separate bots**, one per lane, so my phone shows distinct conversations (see the screenshot in the [README](../README.md)). The four content bots (work / MBA / family / admin) carry the substance; the fifth, ops bot stays quiet unless the fleet itself needs me (see [09 · The ops lane](09-the-ops-lane.md)).

```mermaid
flowchart TB
    subgraph lanes
        em[💼 Work jobs]
        wemba[🎓 MBA jobs]
        fam[👨‍👩‍👧 Family jobs]
        tax[🧾 Admin job]
    end
    em -->|work bot| t1[📱 Work chat]
    wemba -->|mba bot| t2[📱 MBA chat]
    fam -->|family bot| t3[📱 Family chat]
    tax -->|admin bot| t4[📱 Admin chat]
    t1 & t2 & t3 & t4 --> me([👤 One phone,<br/>separate threads])
    me -->|"reply: 'done: X'"| back[(🧠 memory<br/>updated)]
```

Two things make this pleasant rather than spammy:
1. **Separate threads** keep work/school/family/admin mentally separate, I can mute one without losing the others.
2. **It's a two-way channel.** I reply `done: <thing>` and the relevant agent marks it complete in memory; I correct it and that's remembered. The bots aren't just broadcasting, they're a conversation. And I can *ask* on demand: a corpus query returns instantly, no scheduled job needed. For the genuinely hard questions there's an escalation prefix, `deep:`, that has the bot gather the facts cheaply and then hand them to a frontier reasoning model ([many minds, one call](18-many-minds-one-call.md)).

---

## The whole day on one clock

```mermaid
flowchart LR
    dawn["🌅 ~20:30 UTC<br/>(my morning)"] --> briefs[Work + MBA + Family<br/>morning briefs fire<br/>after their watchers]
    briefs --> day["☀️ daytime<br/>frequent pollers:<br/>family/relocation email,<br/>drive + canvas watchers"]
    day --> eve["🌆 09:00-11:00 UTC<br/>EOD wraps<br/>(work, MBA)"]
    eve --> night["🌙 03:55-04:30<br/>lane audits +<br/>drift checks (self-care)"]
    night --> sun["📅 Sunday extras<br/>weekly synthesis, evals,<br/>podcast↔course bridge"]
    sun --> dawn
```

Roughly: **morning = brief me**, **daytime = catch anything urgent**, **evening = wrap up**, **night = the fleet checks its own health**, **Sunday = the deeper weekly thinking**. Same loop every day, ~80 jobs, one small server, under a hundred dollars a month all in.

---

> 🗺️ **Want it all in one picture?** See [08 · The fleet map](08-the-fleet-map.md), every job above, every connection, and which ones ping Telegram, on a single page.

---
**Next:** [07 · How I built this →](07-how-i-built-this.md)

**Back to:** [README](../README.md) · [Architecture](02-architecture.md) · [Memory](04-memory.md) · [Design principles](05-design-principles.md) · [Fleet map](08-the-fleet-map.md)
