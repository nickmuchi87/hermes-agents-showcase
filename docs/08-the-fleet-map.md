# 8 · The fleet map: everything, on one page

This is the **whole system in one picture**: the fleet's five lanes, what each cluster of jobs does, how they connect, and exactly which ones reach my phone over Telegram.

If you only look at one diagram in this repo, make it this one. (The [schedule](06-the-schedule.md) lists every job with its time; this is the *visual* of how they wire together.)

## How to read it

| Symbol | Meaning |
|--------|---------|
| 🧠 | **Agent job**: calls the AI to read, judge, and write. Costs a little money. |
| ⚙️ | **No-agent job**: a script, deterministic or making its own direct model calls. Most jobs are these. |
| 📱 | **Pings my phone**: surfaces to that lane's Telegram bot. |
| 🗃️ → memory | Writes data other jobs read later. I'm *not* pinged. |
| dashed arrow | "Tomorrow reads yesterday", a memory loop across days. |

> All times are **my local time** (the scheduler moved off UTC in the autumn; see [the schedule](06-the-schedule.md)).

---

## The whole fleet, on one page

The fleet is about 135 jobs, so one all-in-one graph renders too small to read on GitHub. So here it is in **two zooms**: first the *shape* of the whole thing, then **each content lane up close**. Until August the close-ups drew one box per job. At this size that stopped being readable, so each box is now a *cluster* of jobs that do one kind of work, with a count; the [schedule](06-the-schedule.md) has the full list. Same colour key throughout, **green = pings my phone**, purple = AI/agent, grey = free plumbing, amber = shared memory, blue = Telegram bots.

### Zoom 1, the shape of the whole fleet

```mermaid
flowchart LR
    SRC["📡 SOURCES<br/>Gmail×3 · Calendar · Drive ·<br/>markets / IMF / ratings / press ·<br/>research · podcasts · Canvas"]:::src
    WORK["💼 WORK · 46 jobs<br/>markets · credit · flows · research"]:::work
    MBA["🎓 MBA · 34 jobs<br/>coursework · deadlines · proof"]:::mba
    FAM["👨‍👩‍👧 FAMILY · 20 jobs + school helpers<br/>school · bills · calendar"]:::fam
    ADM["🧾 ADMIN · 4 jobs<br/>paperwork → Drive"]:::adm
    OPS["🛟 OPS · 30 jobs<br/>watches the content lanes"]:::ping
    MEM[("🧠 SHARED MEMORY")]:::mem
    BW(["🤖 Work bot"]):::bot
    BM(["🤖 MBA bot"]):::bot
    BF(["🤖 Family bot"]):::bot
    BA(["🤖 Admin bot"]):::bot
    BO(["🤖 Ops bot"]):::bot
    ME(["👤 my phone<br/>5 threads"]):::me

    SRC --> WORK & MBA & FAM & ADM
    WORK & MBA & FAM --> MEM
    MEM -. "diffs · cross-lane links" .-> WORK & MBA
    WORK --> BW
    MBA --> BM
    FAM --> BF
    ADM --> BA
    WORK & MBA & FAM -. "job status" .-> OPS
    OPS -. "safe auto-fix" .-> WORK
    OPS --> BO
    BW & BM & BF & BA & BO --> ME
    ME -. "reply or tap a button" .-> MEM

    classDef src fill:#eceff1,stroke:#607d8b,color:#263238;
    classDef work fill:#ede7f6,stroke:#5e35b1,color:#311b92,stroke-width:2px;
    classDef mba fill:#e8eaf6,stroke:#3949ab,color:#1a237e,stroke-width:2px;
    classDef fam fill:#fce4ec,stroke:#ad1457,color:#880e4f,stroke-width:2px;
    classDef adm fill:#fbe9e7,stroke:#bf360c,color:#7f2a0a,stroke-width:2px;
    classDef ping fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px;
    classDef mem fill:#fff8e1,stroke:#f9a825,color:#5f4300,stroke-width:2px;
    classDef bot fill:#e3f2fd,stroke:#1565c0,color:#0d47a1;
    classDef me fill:#fff,stroke:#000,color:#000,stroke-width:2px;
```

Three content lanes write into one shared memory, a fourth (admin) deliberately keeps to itself, and all four speak through separate bots; the ops lane sits above and watches all four. Now the detail, one lane at a time.

### Zoom 2a, 💼 WORK lane (46 jobs)

The pattern to notice: a stack of cheap **watchers** gather data first, then **one** brief reads all of it. The evening repeats the shape in miniature. New since August: a layer of **datasets** that the weekly and monthly jobs read. Green nodes surface to me.

```mermaid
flowchart TB
    watch["⚙️ morning watchers · 9 jobs · 06:12-06:55<br/>press, ratings, policy, research, X scan,<br/>competitors, newsletters, index event"]:::plumb
    data["⚙️ datasets · 6 jobs<br/>fund flows (twice a day), bond tenders,<br/>repo benchmark, tagged news"]:::plumb
    eml["🧠 06:45 · em_email_digest<br/>triage the work inbox"]:::agent
    brief["⚙️📱 07:15 · em_morning_brief<br/>reads ALL of it + memory → the brief"]:::ping
    after["⚙️ after the brief · 4 jobs<br/>archive, coverage check,<br/>vault snapshot, memory ingest"]:::plumb
    look["⚙️📱 lookahead · 3 a day<br/>three-day heads-up"]:::ping
    eve["⚙️🧠 evening scans · 3 jobs<br/>X scan, regional headlines, press"]:::plumb
    eod["🧠📱 19:00 · em_eod_nudge<br/>end-of-day wrap"]:::ping
    crit["⚙️ 19:25 · critic re-reads the wrap<br/>19:40 · archive"]:::plumb
    pod["⚙️📱 podcasts + newsletters · 4 jobs<br/>queue sync, course context, synthesis<br/>three nights a week, quant picks"]:::ping
    wk["⚙️🧠📱 weekly + monthly · 11 jobs<br/>flow rotation, week synthesis, AI-in-investing note,<br/>news review, fund-range reviews, dataset reports"]:::ping
    hk["⚙️ housekeeping · 3 jobs<br/>lane audit, skill drift, dashboard check"]:::plumb
    mem[("🧠 memory")]:::mem
    bot(["🤖 Work bot"]):::bot

    watch --> brief
    data --> brief
    eml --> brief
    mem -. "yesterday's diff" .-> brief
    brief --> bot
    brief --> after --> mem
    look --> bot
    eve --> eod --> bot
    eod --> crit --> mem
    data --> wk --> bot
    pod --> bot

    classDef agent fill:#ede7f6,stroke:#5e35b1,color:#311b92;
    classDef plumb fill:#f5f5f5,stroke:#9e9e9e,color:#424242;
    classDef ping fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px;
    classDef mem fill:#fff8e1,stroke:#f9a825,color:#5f4300,stroke-width:2px;
    classDef bot fill:#e3f2fd,stroke:#1565c0,color:#0d47a1,stroke-width:2px;
```

### Zoom 2b, 🎓 MBA lane (34 jobs)

Three clusters: the **study help**, the **task list and its proof**, and the **door** that decides what may enter the list at all. Canvas sits above all of it as the source of truth.

```mermaid
flowchart TB
    canvas["⚙️ Canvas truth · 5 jobs<br/>reconcile every 3h, catch-up every 15 min,<br/>heartbeat, pipeline health, cadence report"]:::plumb
    alert["⚙️📱 canvas_deadline_alert · every 15 min<br/>24h and 3h before an unsubmitted item,<br/>with Done / Not yet buttons"]:::ping
    door["⚙️📱 the door · pending_tasks<br/>email-made items wait here:<br/>Track / Ignore"]:::ping
    cos["⚙️ task list · 5 jobs<br/>chief of staff (morning + evening),<br/>reconcile, commitments, email close"]:::plumb
    mail["⚙️🧠📱 university mail · 3 jobs<br/>5-minute watcher, four daily sweeps,<br/>professor-email radar"]:::ping
    brief["🧠 06:30 · daily_wemba_brief<br/>then a critic re-reads it"]:::agent
    study["🧠📱 study help · 5 jobs<br/>pre-class brief and pack, study brief,<br/>evening nudge, load forecast"]:::ping
    shelf["⚙️📱 reading_shelf · hourly<br/>is every reading in my Drive folder?"]:::ping
    kb["⚙️📱 course knowledge graph · 3 jobs<br/>Drive watch, new files in, weekly insights"]:::ping
    synth["⚙️ Mon · weekly_synthesis<br/>model panel + chair write course notes"]:::agent
    podc["⚙️📱 Sun · podcast_weekly_card<br/>top 10 of the listen-queue, with buttons"]:::ping
    guard["⚙️ the rest · 6 jobs<br/>matching eval, lane audit, calendar sync,<br/>lookahead, tagger + monthly report"]:::plumb
    mem[("🧠 shared memory")]:::mem
    bot(["🤖 MBA bot"]):::bot

    canvas -. "only a submission closes course work" .-> cos
    canvas --> alert --> bot
    mail --> door
    door -. "Track" .-> cos
    cos --> brief
    brief -. "delivered inside Today" .-> bot
    study --> bot
    shelf --> bot
    kb --> bot
    podc --> bot
    kb --> mem
    synth --> mem
    guard -. "self-check" .-> mem

    classDef agent fill:#ede7f6,stroke:#5e35b1,color:#311b92;
    classDef plumb fill:#f5f5f5,stroke:#9e9e9e,color:#424242;
    classDef ping fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px;
    classDef mem fill:#fff8e1,stroke:#f9a825,color:#5f4300,stroke-width:2px;
    classDef bot fill:#e3f2fd,stroke:#1565c0,color:#0d47a1,stroke-width:2px;
```

### Zoom 2c, 👨‍👩‍👧 FAMILY lane (20 jobs + school helpers)

The most time-sensitive lane. Around the brief sit the pollers, a **money cluster** where plain scripts stand behind the model, and the **school helpers** (system timers rather than lane jobs).

```mermaid
flowchart TB
    poll["⚙️📱 pollers · 07:00-22:00<br/>imminent events every 30 min,<br/>settling-in mail hourly"]:::ping
    sweep["🧠📱 inbox_sweep · 3 a day<br/>bills, notices, anything with a date"]:::ping
    door["⚙️📱 the door · pending_tasks<br/>bills go straight in; the rest wait:<br/>Track / Ignore"]:::ping
    cos["⚙️ 06:00 · chief_of_staff<br/>tasks + follow-through"]:::plumb
    proof["⚙️📱 receipt_close · every 15 min<br/>a confirmation email or my own reply<br/>closes the task or rolls the bill, with Undo"]:::ping
    brief["⚙️📱 06:30 · daily_family_brief"]:::ping
    ahead["⚙️📱 heads-ups · 3 jobs<br/>lookahead, weather × calendar,<br/>urgent obligations"]:::ping
    money["⚙️📱 money · 4 jobs<br/>forecast, bill-mail guard,<br/>billers check, monthly reconciliation"]:::ping
    school["🏫 school helpers · system timers<br/>email alerter, newsletter reader, calendar watch,<br/>portal check, week ahead, local events"]:::ping
    page["⚙️ household page · 2 timers<br/>feeds a private web page;<br/>carries out a task after one tap"]:::plumb
    wall["⚙️ wall_calendar_sync<br/>kitchen wall display"]:::plumb
    hk["⚙️ housekeeping · 7 jobs<br/>advisor, archive, board mirror, commute check,<br/>weekly digests, lane audit"]:::plumb
    mem[("🧠 memory")]:::mem
    bot(["🤖 Family bot<br/>family group chat"]):::bot

    sweep --> door
    school -. "tasks" .-> door
    door -. "Track" .-> cos
    cos --> brief --> bot
    proof -. "closes" .-> cos
    proof --> bot
    poll --> bot
    ahead --> bot
    money --> bot
    school --> bot
    cos --> page
    page -. "approved action" .-> cos
    brief --> mem
    hk -. "self-check" .-> mem

    classDef agent fill:#ede7f6,stroke:#5e35b1,color:#311b92;
    classDef plumb fill:#f5f5f5,stroke:#9e9e9e,color:#424242;
    classDef ping fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px;
    classDef mem fill:#fff8e1,stroke:#f9a825,color:#5f4300,stroke-width:2px;
    classDef bot fill:#e3f2fd,stroke:#1565c0,color:#0d47a1,stroke-width:2px;
```

### Zoom 2d, 🧾 ADMIN lane (4 jobs)

Still an island: one mailbox in, one Drive folder and one ledger out. It grew a second step (it now works its own review queue before asking me) and a nightly reconcile. It has its own chapter, [26 · The filing clerk](26-the-filing-clerk.md).

```mermaid
flowchart LR
    mail["📨 personal inbox<br/>(attachments only)"] --> sweep["⚙️📱 tax_sweep · every 2nd day<br/>extract → redact → classify → file"]:::ping
    sweep --> drive[("📁 Drive folder<br/>by entity / year")]
    sweep --> ledger[("🗃️ ledger<br/>+ review queue")]
    ledger --> review["⚙️ review step<br/>decides what it can prove,<br/>asks one question about the rest"]:::plumb
    ledger -. "nightly" .-> rec["⚙️ 03:40 · tax_reconcile<br/>ledger vs folders"]:::plumb
    review --> bot(["🤖 Admin bot<br/>'filed 3, decided 2, 1 question'"]):::bot
    sweep --> bot
    classDef ping fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px;
    classDef plumb fill:#f5f5f5,stroke:#9e9e9e,color:#424242;
    classDef bot fill:#e3f2fd,stroke:#1565c0,color:#0d47a1,stroke-width:2px;
```

> The **ops lane** (the supervisory one, 30 jobs) has its own close-up in [09 · The ops lane](09-the-ops-lane.md). It watches all four content lanes.

**Green nodes ping my phone.** Purple nodes think (AI). Grey nodes are free plumbing into the amber memory store. That's the whole fleet: about 135 jobs, of which 17 run an agent loop, and only the briefs, digests and alerts ever interrupt me.

---

## Just the Telegram side: who is allowed to ping me, and when

The single most important design choice is **restraint**: most jobs never reach my phone. Here's only the part that *can* interrupt me, by lane:

```mermaid
flowchart LR
    subgraph today["☀️ TODAY message · 06:35"]
        t1["one message from the family + MBA task lists<br/>a numbered button per item:<br/>done, snooze, mute"]
        t2["it edits itself when a task<br/>is closed anywhere else"]
    end
    subgraph work["💼 WORK bot"]
        direction TB
        a1["em_morning_brief · 07:15<br/>the daily market brief"]
        a2["lookahead · 3 a day<br/>three-day heads-up"]
        a3["em_eod_nudge · 19:00<br/>end-of-day wrap"]
        a4["podcast synthesis / queue<br/>the 2-min read + listen-queue"]
        a5["weekly + monthly reads<br/>flows, news, fund ranges"]
    end
    subgraph mba["🎓 MBA bot"]
        b1["canvas_deadline_alert<br/>24h and 3h, with buttons"]
        b2["preclass_pack / study_brief<br/>prep before class"]
        b3["inbox_sweep · 4 a day<br/>something with a date landed"]
        b4["pending_tasks<br/>'track this?'"]
    end
    subgraph fam["👨‍👩‍👧 FAMILY bot"]
        c1["family_imminent · :00/:30<br/>event starting soon"]
        c2["daily_family_brief · 06:30"]
        c3["money: forecast, bill guard<br/>'a bill landed, or is overdue'"]
        c4["receipt_close<br/>'closed from an email · Undo'"]
        c5["school helpers · daily<br/>notices, newsletters, week-ahead"]
        c6["lookahead / weather_watch<br/>what to prepare for"]
    end
    subgraph adm["🧾 ADMIN bot"]
        e1["tax_sweep · every 2nd day<br/>'filed N, decided M, 1 question'"]
    end
    subgraph ops["🛟 OPS bot"]
        d1["self_heal_watchdog · hourly<br/>only if it escalated something"]
        d2["proptests_report / second_server_watch<br/>only on a failure"]
        d3["correct_push · 19:00<br/>corrections to approve"]
        d4["/health · on demand<br/>I ask, it answers"]
    end

    today --> phone(["📱 my phone"])
    work --> phone
    mba --> phone
    fam --> phone
    adm --> phone
    ops --> phone
    phone -. "I tap a button or reply 'done: X', it sticks" .-> brain[("🧠 task lists")]

    classDef g fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20;
    class today,work,mba,fam,adm,ops g;
```

Two things changed here since August. First, **buttons replaced typed commands** wherever a message asks for a decision: Done / Not yet under a deadline alert, Track / Ignore under a held item, Undo under an automatic close, Apply / Reject under a correction. A tap is quicker than a reply and cannot be misread. Second, the task lists of two lanes now meet in **one morning message** that stays true during the day: when a task is closed by a tap, by an email or by Canvas, the message edits itself and moves the item to "Handled". (The ops lane gets its own chapter: [09 · The ops lane →](09-the-ops-lane.md).)

And it's **two-way**: every bot is a conversation, not a broadcast. I can ask a corpus query and it searches on demand. (More in [memory](04-memory.md).)

---

## The three connection patterns worth noticing

Strip away the boxes and there are really only **four wiring tricks** doing the work:

```mermaid
flowchart LR
    subgraph p1["1 · Watchers feed the brief"]
        direction TB
        w["cheap ⚙️ watchers<br/>gather data first"] --> b["1 🧠 brief reads<br/>all of it at once"]
    end
    subgraph p2["2 · Memory loops across days"]
        direction TB
        t["today's brief"] --> mm[("🧠")]
        mm -. "tomorrow" .-> t2["opens with<br/>'what changed'"]
    end
    subgraph p3["3 · Lanes collaborate via memory"]
        direction TB
        cm["MBA: this term's<br/>course context"] --> mm2[("🧠")]
        mm2 --> br["Work: the podcast picker<br/>scores episodes against<br/>this term's courses"]
    end
    subgraph p4["4 · Scripts stand behind the model"]
        direction TB
        mo["🧠 a model reads,<br/>proposes, drafts"] --> ga["⚙️ a plain rule decides<br/>what is allowed to stick"]
    end
```

1. **Watchers → brief.** Several free scripts do the gathering so the *one* paid AI call only does the judging. (Cost control, [design principles](05-design-principles.md).)
2. **Memory across days.** A brief is archived the moment it's sent, so tomorrow's can open with a diff, *"since yesterday: S&P upgraded the outlook."*
3. **Lanes collaborate.** The MBA lane publishes this term's course context; the work lane's podcast picker reads it and ranks an episode higher when it maps to a paper I am writing. Two agents that never call each other still cooperate, through shared files and memory. (See [memory](04-memory.md).)
4. **Scripts stand behind the model.** The newest pattern, and the one behind most of the growth since August. A model may read an email and say "this looks done" or "this looks like a task"; a short piece of ordinary code then checks the claim against something it can verify (a quote that really is in the email, a submission timestamp, an account number) before anything changes. See [27 · Proof, not promises](27-proof-not-promises.md) and [28 · The door](28-the-door.md).

---
**Next:** [01 · What is an agent? →](01-what-is-an-agent.md) (back to the start)

**Back to:** [README](../README.md) · [Schedule](06-the-schedule.md) · [Architecture](02-architecture.md) · [Memory](04-memory.md)
