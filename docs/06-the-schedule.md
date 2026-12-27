# 6 · The schedule: every job, and how they connect

This is the part people find most surprising: there's no "AI deciding what to do next." The fleet runs on a **boring, deterministic schedule**: about **135 scheduled jobs** across five lanes (four content lanes, plus an ops lane that watches the fleet), and about 35 plain system timers beside them. Each job has a fixed time, a fixed task, and a fixed delivery target. The intelligence is *inside* each job; the orchestration is just a clock.

> **Updated December 2026.** In August this page listed 82 jobs. Most of the growth since is not new AI: it is small scripts that check, close, gate and reconcile. Of the 134 jobs below, **17 run an agent loop**; the other 117 are scripts.

Two kinds of job (recap from [architecture](02-architecture.md)):
- 🧠 **agent** job, invokes the AI to read + judge + write.
- ⚙️ **no-agent** job, a script: deterministic plumbing, or a script that makes its own direct model calls without an agent loop (a few of these run a whole panel of models; they are still "scripts" in the scheduler's eyes). Almost every job is one of these, and since the autumn that includes the morning briefs themselves.

And three **delivery targets**:
- 📱 `telegram`, sends me a message on that lane's bot.
- 🔄 `origin`, delivers to that lane's own channel *when the job has something to say* (so a watcher that found nothing stays quiet).
- 🗃️ `local`, writes data/files other jobs consume; I'm never pinged.

> All times below are **my local time**. Earlier versions of this page were in UTC, because the scheduler was. It now runs on my own clock, which removed a twice-yearly chore: shifting every clock-sensitive job by hand when daylight saving changed. (The job that used to list them, `dst_cron_sweep`, is retired.)

---

## 💼 WORK lane (`em`), 46 jobs

The busiest lane. Notice the **pattern**: cheap no-agent "watcher" scripts run *first* and write data locally; then the morning brief runs and reads everything they gathered. The evening has the same shape in miniature. What is new since August is a third layer: **datasets**. Fund flows, debt-office tenders, a repo benchmark and tagged news are collected every day into small files, and weekly and monthly jobs read those files instead of the open web.

| Time | Job | Type | Delivers | What it does |
|------|-----|------|----------|--------------|
| 04:20 | `insights_tagger` ×2 | ⚙️ | local | Tag yesterday's AI-news items and home-market items into two typed datasets |
| 05:30 | `podcast_term_context` | ⚙️ | local | Refreshes the current course context the podcast picker scores against |
| 06:05 | `debt_office_pull` | ⚙️ | local | Forthcoming government bond tenders → file |
| 06:12 | `competitor_watch` | ⚙️ | local | What peer fund managers published or launched overnight → file |
| 06:15 | `ai_newsletter_radar` | ⚙️ | local | Scans AI newsletters for items worth the brief → file |
| 06:22, 14:22 | `etf_daily_flows` | ⚙️ | local | Daily fund flows from published holdings; the afternoon run picks up issuers that publish late |
| 06:28 | `index_event_monitor` | ⚙️ | local | News on a major bond-index inclusion event → file |
| 06:30 | `policy_commentary` | ⚙️ | local | Think-tank / policy RSS → file |
| 06:30 | `arxiv_research` | ⚙️ | local | Scans new research papers → file |
| 06:30 (Tue/Fri) | `ai_learning_digest` | ⚙️ | 📱 | Twice-weekly digest of AI material worth learning from |
| 06:40 | `press_scan_am` | ⚙️ | local | Morning financial-press scan → file |
| 06:45 | `em_email_digest` | 🧠 | local | Triages the work inbox → digest for the brief |
| 06:45 | `etf_flows_monthly` | 🧠 | origin | Month-end fund-flow figures, on the day they are published; silent otherwise |
| 06:50 | `rating_watcher` | ⚙️ | local | Rating-agency actions → file |
| 06:55 | `x_brief_am` | ⚙️ | local | Regional market scan of X/Twitter via a search-capable model → file |
| 06:55 | `em_digest_publish` | ⚙️ | local | Assembles the day's digest → feed |
| 07:05 | `flow_patterns_watch` | ⚙️ | 📱 | Speaks only when the flow dataset shows an unusual pattern |
| **07:15 (Mon-Fri)** | **`em_morning_brief`** | ⚙️ | 📱 | **Reads ALL the watchers + memory, writes the brief** (now a script with one model call, not an agent loop) |
| 07:30 | `em_brief_archive` | ⚙️ | local | Saves the brief to memory (for tomorrow's diff) |
| 07:30 (Mon) | `etf_weekly_rotation` | ⚙️ | 📱 | Weekly read of where fund money rotated: cash, floating, fixed |
| 07:30 (Fri) | `ai_investing_weekly` | ⚙️ | 📱 | Drafts a weekly AI-in-investing reading note for me to edit |
| 07:40 | `brief_coverage_check` | ⚙️ | local | Did the brief actually use every feed it was handed? Logs the gaps |
| 07:40, 12:40, 17:40 (Mon-Fri) | `lookahead` | ⚙️ | 📱 | Three-day heads-up: events and releases coming that need preparation |
| 07:45 | `vault_daily_snapshot` | ⚙️ | local | Snapshots the day's data vault |
| 07:50 | `agentmemory_ingest` | ⚙️ | local | Ingests the day's outputs into the memory service |
| 08:30, 18:30 | `quant_newsletter` | ⚙️ | 📱 | Picks from a set of quant newsletters |
| 09:30 (Tue-Sat) | `repo_benchmark_watch` | ⚙️ | 📱 | A new overnight repo benchmark against the cash rate and bank bills, one line a day |
| 11:10, 18:10 | `regional_headline_scan` | 🧠 | local | Sweep of central-bank, political and sovereign headlines in the region |
| 13:55 | `em_lane_audit` | ⚙️ | local | Self-check: did everything run? |
| 14:30 | `skills_drift_audit` | ⚙️ | local | Flags if any agent skill has gone stale |
| 18:00 | `x_brief_pm` | ⚙️ | local | The evening twin of `x_brief_am` → file |
| 18:00 | `podcast_queue_sync` | ⚙️ | 📱 | Syncs the shared podcast listen-queue + my ratings |
| 18:20 | `press_scan_pm` | ⚙️ | local | Evening financial-press scan → file |
| **19:00 (Mon-Fri)** | **`em_eod_nudge`** | 🧠 | 📱 | **End-of-day wrap: what moved, what needs me tomorrow** |
| 19:25 (Mon-Fri) | `em_eod_critic` | ⚙️ | local | A second model re-reads the wrap against its sources; speaks only on a finding |
| 19:40 (Mon-Fri) | `em_eod_archive` | ⚙️ | local | Saves the EOD wrap to memory |
| 22:00 (Sun/Wed/Fri) | `podcast_weekly_synthesis` | ⚙️ | 📱 | Cross-episode podcast synthesis → a 2-min read |
| 08:00 (Sun) | `news_weekly_review` | 🧠 | 📱 | Weekly review of the week's market/news coverage |
| 17:30 (Sun) | `em_week_synth` | ⚙️ | 📱 | Weekly synthesis over the week's briefs, research and tenders |
| 18:00 (Sun) | `kb_insights_weekly` | ⚙️ | 📱 | Weekly insights from the lane's knowledge base |
| 08:00 (Mon) | `dashboard_monitor` | ⚙️ | 📱 | Checks a personal dashboard is up and healthy |
| 08:00 (2nd) | `insights_report` ×2 | ⚙️ | 📱 | Monthly report from each tagged dataset |
| 08:00 and 22:00 (18th) | `fund_range_review` ×2 | 🧠 | 📱 | Monthly read of two competitors' fund ranges: launches, fee changes, flows |

**Also on the clock, outside the main scheduler:** work helpers that need no agent and no lane state run as system timers:

| When | Helper | What it does |
|------|--------|--------------|
| daily, before the brief | `brief_prefetch` | Fetches the market snapshot, yield curves and calendar into one file, so the brief's one model call never waits on a slow feed |
| daily | `coupon_prealert` | Looks a few business days ahead for bond coupon payments in the funds' universe |
| daily | `results_credit_watch` | During reporting season: company results → one-line credit read-throughs for the brief |
| daily | `exchange_announcements_watch` | Exchange notices about competing funds |
| after each speech | `central_bank_speech_followup` | Follows up scheduled central-bank speeches once the text is out |

**The connection:** a stack of cheap watchers (06:05→07:05) feed the **07:15 morning brief**, which is archived (07:30) so that *tomorrow's* brief can open with "here's what changed since yesterday." The evening mirrors it: `x_brief_pm`, `regional_headline_scan` and `press_scan_pm` land in the hour before the **19:00 EOD wrap**, and a critic re-reads the wrap twenty-five minutes later.

```mermaid
flowchart LR
    w1[x_brief_am] & w2[rating_watcher] & w3[policy_commentary] & w4[press_scan_am] & w5[em_email_digest] & w6[datasets:<br/>flows, tenders, tagged news] --> brief[⚙️ 07:15 MORNING BRIEF]
    mem[(🧠 yesterday's<br/>brief in memory)] --> brief
    brief --> phone[📱 sent to me]
    brief --> arch[07:30 archive → memory]
    arch -.tomorrow's diff.-> mem
    e1[x_brief_pm] & e2[regional_headline_scan] & e3[press_scan_pm] --> eod[🧠 19:00 EOD WRAP]
    eod --> phone
    eod --> crit[19:25 critic re-reads it]
```

---

## 🎓 MBA lane (`wemba`), 34 jobs

Study help on top, and under it a thick layer of guardrails that keep the task list honest: Canvas is the source of truth for course work, and nothing else is allowed to contradict it. Two of those guardrails have their own chapters: [27 · Proof, not promises](27-proof-not-promises.md) and [28 · The door](28-the-door.md).

| Time | Job | Type | Delivers | What it does |
|------|-----|------|----------|--------------|
| every 5 min | `inbox_watch` | ⚙️ | 📱 | University mail that is actionable now (trusted sender, confirmed meeting time); silent otherwise |
| every 15 min | `canvas_catchup` | ⚙️ | 📱 | Quick poll between full reconciles, so a fresh submission is ticked off in minutes |
| every 15 min | `canvas_deadline_alert` | ⚙️ | local | One alert at 24 hours and one at 3 hours for an unsubmitted item; sends its own message with Done / Not yet buttons |
| every 30 min | `drive_watch` | ⚙️ | origin | Watches Google Drive for new coursework |
| every 30 min | `preclass_brief` | ⚙️ | origin | If a class is imminent, preps a brief |
| :05, :35 | `pending_tasks` | ⚙️ | local | The entry gate's waiting room: asks me Track / Ignore about held items |
| hourly | `canvas_health` | ⚙️ | 📱 | Watches the Canvas pipeline itself; alerts if polling breaks |
| hourly, 07-22 | `reading_shelf` | ⚙️ | 📱 | Checks every reading for the coming classes is actually in my Drive folder; fetches what is missing |
| every 3h | `canvas_truth` | ⚙️ | local | Reconciles course data against Canvas (the source of truth) |
| every 3h | `email_close` | ⚙️ | local | Closes ledger items when email shows they got done |
| every 6h | `canvas_heartbeat` | ⚙️ | local | Checks the Canvas session/data is still fresh |
| 04:20 | `insights_tagger` | ⚙️ | local | Tags yesterday's course items into a typed dataset |
| 06:00 | `assignment_reconcile` | ⚙️ | local | Reconciles assignments vs. evidence they got done |
| 06:10 | `chief_of_staff` | ⚙️ | local | Tracks deadlines *and* follow-through (morning pass) |
| 06:15 | `calendar_sync` | ⚙️ | local | Keeps the class calendar in sync |
| 06:30 | `daily_wemba_brief` | 🧠 | local | Daily study brief: deadlines, new materials, university email |
| 06:30 | `commitments` | ⚙️ | local | Mines my sent mail for promises I made → the brief's "you owe" block |
| 06:55 | `brief_critic` | ⚙️ | local | A second model re-reads the brief against the task list and inbox; silent when clean |
| 07:05, 12:05, 17:05 | `lookahead` | ⚙️ | 📱 | Three-day heads-up for the school week |
| 07:15 | `prof_email_radar` | 🧠 | origin | Scans course/professor email for what needs action |
| 08:00, 12:00, 16:00, 20:00 | `inbox_sweep` | 🧠 | 📱 | Four passes over university mail for anything with a date; it may add, never mark done |
| 13:55 | `wemba_lane_audit` | ⚙️ | local | Self-check |
| 19:00 | `chief_of_staff_eod` | ⚙️ | origin | Evening pass; open questions go out numbered, with Done / Tomorrow / Drop buttons |
| 19:00 (Mon/Thu) | `preclass_pack` | 🧠 | 📱 | Deeper pre-class prep pack before class days |
| 19:30 | `study_brief` | 🧠 | 📱 | A study partner's brief for the next class: the argument to walk in with, not the timetable |
| 20:45 | `kb_drive_watch` | ⚙️ | 📱 | New course files → the course knowledge graph |
| 21:00 | `wemba_eod_nudge` | 🧠 | local | End-of-day: tomorrow's prep |
| 18:05 (Sun) | `podcast_weekly_card` | ⚙️ | local | The top 10 of the podcast queue as one card with buttons, sent as its own message; replaced the work lane's nightly picks ([22](22-the-queue-that-learns-my-taste.md)) |
| 18:10 (Sun) | `kb_insights_weekly` | ⚙️ | 📱 | Weekly insights from the course knowledge graph |
| 20:00 (Sun) | `matcher_eval` | ⚙️ | 📱 | Runs the labeled matching-eval regression suite |
| **08:00 (Mon)** | **`weekly_synthesis`** | ⚙️ | origin | A model panel writes the week's citation-checked course notes; a stronger model chairs the panel against the sources |
| 08:00 (Mon) | `load_forecast` | 🧠 | origin | Forecasts the coming week's coursework load |
| 08:00 (Mon) | `canvas_cadence_report` | ⚙️ | 📱 | Weekly Canvas coverage/cadence report |
| 08:00 (2nd) | `insights_report` | ⚙️ | 📱 | Monthly report from the tagged course dataset |

**The completion loop, tightened three times.** In July Canvas went from a daily reconcile to every three hours plus a 15-minute catch-up. In November a false close taught the lane that *"graded" is not "submitted"*: a professor's comment on a missing submission arrives as a grade notification, and the lane had ticked the task off. Now only a submission timestamp closes course work, an unattended job cannot mark course work done unless Canvas agrees, and my own "done" in chat is never second-guessed. In December the same idea reached email: a reply check runs every 30 minutes and closes a "reply to…" task once I have had the last word on the thread. The full story is [27 · Proof, not promises](27-proof-not-promises.md).

**Also on the clock:** three system timers pull university mail, the university calendar and a Drive scan on their own short cycles, and feed the jobs above.

---

## 👨‍👩‍👧 FAMILY lane (`family`), 20 jobs

The most time-sensitive lane. The centre of gravity is school life, bills and the household calendar. Since November almost everything the lane sends goes to a **family group chat** that my wife is in too, so a reminder reaches whoever can act on it; approvals that only I should give go to my own chat.

| Time | Job | Type | Delivers | What it does |
|------|-----|------|----------|--------------|
| :00, :30 (07-22) | `family_imminent` | ⚙️ | 📱 | Imminent family-calendar events → pings |
| :15 (07-22) | `relocation_emails` | ⚙️ | 📱 | Settling-in email (lease, utilities, school admin) → pings |
| :05, :35 | `pending_tasks` | ⚙️ | local | The entry gate's waiting room; asks me Track / Ignore at 8am, 1pm and 6pm |
| 05:30 (Mon-Fri) | `commute_check` | 🧠 | origin | Before the school run: disruptions on the route |
| 06:00 | `chief_of_staff` | ⚙️ | local | Pulls tasks + checks follow-through (before the brief) |
| 06:15 | `family_advisor` | ⚙️ | local | Proactive advisor pass: what to do, blind spots, connections across sources |
| 06:30 | `daily_family_brief` | ⚙️ | 📱 | Morning family brief: today's events + actions |
| 06:45 | `family_brief_archive` | ⚙️ | local | Saves the brief to memory |
| 06:45, 12:45, 17:45 | `lookahead` | ⚙️ | 📱 | Three-day heads-up: what needs buying, booking or packing |
| 07:00 | `notion_sync` | ⚙️ | local | Mirrors the task board to a shared workspace page |
| 07:10, 12:10, 17:10 | `weather_watch` | ⚙️ | 📱 | Bad weather crossed with the calendar: speaks only when rain or heat hits something we planned |
| 08:00, 13:00, 18:00 | `inbox_sweep` | 🧠 | 📱 | Three daytime passes over household email for bills, notices and anything with a due date |
| 08:15 | `money_forecast` | ⚙️ | 📱 | What is due to leave the account over the coming weeks |
| every 15 min, 07:00-22:00 | `bill_mail_guard` | ⚙️ | 📱 | Model-free check: a bill email that is not paid, not tracked and not yet mentioned gets a task and a line. It also copies the amount a new bill states onto its standing bill ([chapter 27](27-proof-not-promises.md)) |
| 12:00, 18:00 | `cos_urgent` | ⚙️ | 📱 | Pings only if something is about to fall due |
| 13:55 | `family_lane_audit` | ⚙️ | local | Self-check |
| 06:30 (Mon) | `family_insights_digest` | ⚙️ | 📱 | Weekly digest of what the lane has learned |
| 07:30 (Mon) | `relocation_sweep` | ⚙️ | 📱 | Weekly settling-in checklist sweep |
| 08:30 (Mon) | `billers_check` | ⚙️ | 📱 | Checks the list of who we pay, and on which account, against what the mail shows |
| 06:30 (2nd) | `bill_reconciliation` | ⚙️ | 📱 | Monthly: every bill the lane knows about vs. evidence it was paid |

**Also on the clock, outside the main scheduler:** the school and household helpers run as system timers:

| When | Helper | What it does |
|------|--------|--------------|
| every 15 min | `receipt_close` | Reads new confirmation emails and my own replies, and closes the task they prove done, with an Undo button. A receipt for a standing bill moves it to its next due date ([chapter 27](27-proof-not-promises.md)) |
| every 30 min | `school_email_alerter` | School email → the family chat, fast |
| hourly, daytime | `newsletter_engine` | Reads new school newsletters → tasks, a searchable archive, and a push when one of our children is named |
| daily | `school_calendar_watch` | Watches the school's public calendar; keeps only entries for our children's year levels |
| daily | `wall_calendar_sync` | Pushes the family calendar to a wall display in the kitchen; a nightly check confirms the display is still drawing it |
| Sun | `week_ahead` | One unified "family week ahead" digest |
| Thu | `local_events` | Community/council events digest, filtered to the kids' ages |
| every 5 min / every minute | `household_page_push`, `household_page_requests` | Feed a small private web page with the household list, and carry out a task from it once one of us approves ([chapter 29](29-from-nudging-to-doing.md)) |
| daily | `practice_page_report`, `practice_page_alert` | A report from our son's practice page, and an alert when it has gone quiet |
| each morning | `school_portal_check` | Runs on a home machine (the portal needs a real browser); posts the day's school notices |

**The connection:** the brief (06:30) gives the calm overview, preceded by a chief-of-staff pass (06:00) that reconciles the task list first; the frequent pollers handle anything urgent *between* briefs; and three model-free guards stand behind the model for money (`bill_mail_guard`, `billers_check`, `bill_reconciliation`). That last layer exists because of a miss: we had two electricity accounts with one supplier, the lane tracked one bill, and paying the old account's final bill rolled the reminder forward three months while the new account's first bill sat unread. The rule the lane took from it: a model that reads the inbox may *mention* a bill, but a plain script decides whether a bill is tracked. (Failure 9 in [11 · When it goes wrong](11-when-it-goes-wrong.md).)

---

## 🧾 ADMIN lane (`tax`), 4 jobs

The filing clerk for household paperwork. It began as one job a day; it is now four, and still an island. It has its own chapter, [26 · The filing clerk](26-the-filing-clerk.md).

| Time | Job | Type | Delivers | What it does |
|------|-----|------|----------|--------------|
| 06:20 (every 2nd day) | `tax_sweep` | ⚙️ | 📱 | Sweeps personal email for tax-relevant attachments; extracts, redacts, classifies, files; then works its own review queue before asking me anything |
| 03:40 | `tax_reconcile` | ⚙️ | 📱 | Nightly: the ledger against the Drive folders; silent when they agree |
| 10:00 (1st) | `property_check` | ⚙️ | 📱 | Monthly look that prints a yearly rental check only when it is due |
| 10:00 (1 July) | `tax_fy_pack` | ⚙️ | 📱 | Once a year: the accountant pack for the financial year that just ended |

**The connection:** it reads one mailbox, writes one Drive folder and one ledger. Since November it has one narrow link outward: when I tell the family bot something that matters for tax (or the reverse), a short note crosses between the two, so I do not have to say it twice.

---

## 🛟 OPS lane (`ops`), 30 jobs

The supervisory lane. It produces no "content"; it watches all four content lanes and keeps the fleet honest. It gets its own chapter, [09 · The ops lane](09-the-ops-lane.md), and the newer machinery is in [30 · Boring on purpose](30-boring-on-purpose.md).

| Time | Job | Type | Delivers | What it does |
|------|-----|------|----------|--------------|
| hourly | `self_heal_watchdog` | ⚙️ | 📱 | Fixes safe/reversible failures on its own, escalates the rest |
| hourly | `runledger_sweep` | ⚙️ | local | Sweeps every job's run record into one ledger (the fleet's flight recorder) |
| every 15 min | `state_db_splitbrain_check` | ⚙️ | local | Tripwire for a database that has split into two copies |
| every 30 min | `remediation_triage` | ⚙️ | local | Triages any errored jobs across all lanes |
| every 2h | `second_server_watch` | ⚙️ | 📱 | Reads a health file the fleet's second server publishes; speaks only when something is wrong |
| every 6h | `observer_digest` | ⚙️ | local | Failures *inside* agent runs that a job's exit status cannot show |
| every 6h | `state_db_snapshot` | ⚙️ | local | Consistent snapshots of each lane's database |
| 8 times a day | `followthrough_check` | ⚙️ | local | After each brief and sweep: did what the bots *said* turn into a task or a calendar entry? Fixes up to five gaps, reports the rest |
| 00:45 | `starmap_bridge` | ⚙️ | local | Bridges the fleet skill-graph into memory |
| 04:15 | `insights_tagger` | ⚙️ | local | Tags yesterday's bot behaviour into a typed dataset |
| 05:45 | `remediation_brain_shadow` | 🧠 | local | Shadow-mode "brain": drafts fixes, changes nothing |
| 06:05 | `remediation_propose` | ⚙️ | local | Surfaces the drafted fixes |
| 06:00, 18:00 | `fleet_health` | ⚙️ | local | The twice-daily readiness board (SITREP) |
| 06:15 | `cost_tracker` | ⚙️ | local | Tracks daily model/API spend |
| 06:20 | `contract_checks` | ⚙️ | local | Checks cross-job contracts: feeds fresh, formats intact, invariants hold |
| 06:35 | `morning_ops_digest` | ⚙️ | local | Overnight fleet status |
| **06:35** | **`today_digest`** | ⚙️ | local | **Builds the one "Today" message from the family and MBA task lists and sends it itself, with a button per item** |
| 06:50 | `proptests_report` | ⚙️ | 📱 | Result of the nightly property tests; silent on a pass |
| 07:45 | `repeat_detector` | ⚙️ | local | Did a lane say the same thing again, or contradict something settled? |
| 08:30 | `today_attach_late` | ⚙️ | local | Adds items that landed after the Today message went out |
| 19:00 | `correct_push` | ⚙️ | 📱 | Corrections waiting for a decision, with Apply / Reject buttons |
| 00:00 (Mon) | `bak_rotation` | ⚙️ | local | Rotates backups |
| 06:00 (Mon) | `model_price_watch` | ⚙️ | local | Weekly watch on model prices/availability |
| 06:20 (Mon) | `fleet_risk_digest` | ⚙️ | local | Weekly read of where the fleet is fragile |
| 06:25 (Mon) | `weekly_feedback_review` | ⚙️ | local | Reviews the week's 👍/👎 verdicts on fleet output and proposes tweaks |
| 06:45 (Mon) | `agentmemory_insights_digest` | ⚙️ | local | Weekly digest of memory-service insights |
| 19:30 (Mon) | `fleet_standup` | ⚙️ | local | What each lane hit this week, turned into lessons another lane could use |
| 17:00 (Sun) | `fleet_retro` | ⚙️ | local | Weekly retro over job failures, model usage and critic findings |
| 17:00 (Sun) | `correct_weekly` | ⚙️ | 📱 | Weekly nudge when mistakes were logged or an enforcement check fails |
| 08:00 (2nd) | `insights_report` | ⚙️ | 📱 | Monthly report from the bot-behaviour dataset |

Look at the Delivers column: almost everything is `local`. In August most of these jobs messaged me. Now they write to files, and the few that matter are folded into one morning message or speak only on a failure. The ops lane got twice as big and quieter.

**Also on the clock:** the fleet's own plumbing runs as system timers: an hourly git snapshot of every lane's code and prompts, an off-box backup, a relay that tells an external monitor each job ran, a pager, the nightly property tests, and a janitor for idle browser tabs.

---

## How it all delivers: Telegram bots, one per lane

Every "📱" above lands in Telegram, but through **separate bots**, one per lane, so my phone shows distinct conversations (see the screenshot in the [README](../README.md)). The four content bots (work / MBA / family / admin) carry the substance; the fifth, ops bot stays quiet unless the fleet itself needs me (see [09 · The ops lane](09-the-ops-lane.md)).

```mermaid
flowchart TB
    subgraph lanes
        em[💼 Work jobs]
        wemba[🎓 MBA jobs]
        fam[👨‍👩‍👧 Family jobs]
        tax[🧾 Admin jobs]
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
2. **It's a two-way channel.** I reply `done: <thing>`, or tap a button under the message, and the relevant task is closed; I correct it and that's remembered. The bots aren't just broadcasting, they're a conversation. And I can *ask* on demand: a corpus query returns instantly, no scheduled job needed. For the genuinely hard questions there's an escalation prefix, `deep:`, that has the bot gather the facts cheaply and then hand them to a frontier reasoning model ([many minds, one call](18-many-minds-one-call.md)).

---

## The whole day on one clock

```mermaid
flowchart LR
    dawn["🌅 06:00-07:30<br/>(my morning)"] --> briefs[Work + MBA + Family<br/>morning briefs fire<br/>after their watchers]
    briefs --> day["☀️ daytime<br/>frequent pollers:<br/>family/relocation email,<br/>drive + canvas watchers"]
    day --> eve["🌆 19:00-21:00<br/>EOD wraps<br/>(work, MBA)"]
    eve --> night["🌙 overnight<br/>property tests, snapshots,<br/>reconciles (self-care)"]
    night --> sun["📅 Sunday / Monday extras<br/>weekly synthesis, evals,<br/>retros"]
    sun --> dawn
```

Roughly: **morning = brief me**, **daytime = catch anything urgent**, **evening = wrap up**, **night = the fleet checks its own health**, **Sunday and Monday = the deeper weekly thinking**. Same loop every day, about 135 jobs, one small server.

---

> 🗺️ **Want it all in one picture?** See [08 · The fleet map](08-the-fleet-map.md): the jobs above grouped into clusters, every connection, and which ones ping Telegram.

---
**Next:** [07 · How I built this →](07-how-i-built-this.md)

**Back to:** [README](../README.md) · [Architecture](02-architecture.md) · [Memory](04-memory.md) · [Design principles](05-design-principles.md) · [Fleet map](08-the-fleet-map.md)
