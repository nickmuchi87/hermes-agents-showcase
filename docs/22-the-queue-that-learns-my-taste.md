# 22 · The queue that learns my taste: podcasts, rated in my own words

[Chapter 03](03-the-digest-pipeline.md) turned 20 hours of podcasts into a 2-minute read, and [chapter 15](15-cross-episode-synthesis.md) tied those episodes into themes. Both had the same blind spot: they told me what each episode was *about*, then guessed whether I'd want it. The guess was bad, and this chapter is about teaching the fleet to stop guessing.

> **A recommendation that doesn't learn from you is just a stranger's opinion, repeated.**

> **Updated December 2026.** The first half of this chapter is the summer version. Three things in it have changed since, and [the second half](#december-the-queue-was-fine-the-delivery-was-not) says why: a strong model now scores each episode, the show and the guest no longer count, and the nightly picks are gone.

## The thing that annoyed me

The weekly digest labeled every episode "listen" or "skim". Fine idea, weak execution:

- The label was a **one-shot guess** from the model, made fresh each week. It knew nothing about *my* taste, so the same episode could be "listen" one week and "skim" the next.
- It kept **re-recommending things I'd already heard**. No memory of what I'd done.
- It couldn't handle a **high-variance show**. Odd Lots is mostly not-for-me and then one hedge-fund episode is exactly for me. Per-show reputation can never catch that. Only judging the *episode's content against my actual taste* can.

Two concrete misses on the day I finally complained: an Odd Lots hedge-fund episode and Beyond the Pilot's "Routing Wars" were both flagged "skim". I wanted both.

## The fix: a queue I talk to, that learns from how I rate

One shared listen-queue now spans both the work and MBA lanes, and I manage it in plain language from **either** bot. Three things I can say:

- **"what's next?"** → a ranked up-next list, what I've recently finished, and the counts. No AI runs for this; it's a straight read, so it's instant and never drifts.
- **"listened to the Claire Vo episode, 7/10, a bit long"** → marks it done, stores the score *and my reason*, and re-learns.
- **"skip the X one"** → marks it skipped, a soft thumbs-down.

Every suggestion comes with a one-line *why* that says what it's leaning on and how much it has to go on ("you rate this show highly, 3 episodes in").

```mermaid
flowchart LR
    dig["📰 weekly digest<br/>(both lanes, same corpus)"] --> q["🎧 listen-queue"]
    q --> ask["🗣️ 'what's next?'"]
    ask --> rank["📊 ranked picks + why"]
    rank --> me(("🎧 I listen"))
    me --> rate["🗣️ '7/10, a bit long'"]
    rate --> learn["🧠 re-learn my taste"]
    learn -.updates.-> q
```

## How it learned at first (and why there was no AI in the ranking)

The old engine let a model *order* the list, and that's exactly what felt arbitrary. So the ranking became **plain arithmetic on my own ratings**, deterministic, inspectable, same input always gives the same order:

- Each thing I rate teaches three axes: the **show**, the **topic**, and the **guest**. A 9/10 for a Matt Marshall episode nudges his name, his show, and its topic all upward.
- Small samples are pulled toward neutral (a Bayesian shrink), so one rating doesn't crown a whole show. Confidence grows only as the ratings do.
- New episodes I've never seen a signal for get a **cold-start prior**: one cheap model call at ingestion reads the episode and scores how well it matches my taste, so the queue isn't blank for anything novel.

Separately, the model distills a short, **human-readable taste profile from my written reasons**, not a prompt I hand-wrote, but a LIKES/DISLIKES summary built from what I actually said, each line citing the rating behind it. I can open and edit it. It's re-distilled every few new ratings, not every time, to keep it cheap.

```mermaid
flowchart TB
    r["⭐ my 1-10 ratings + reasons"] --> a["📐 per-show / topic / guest affinities<br/>(shrunk toward neutral)"]
    r --> p["📝 distilled taste profile<br/>(my words, editable)"]
    new["🆕 unseen episode"] --> c["🤖 one cheap call → taste prior"]
    a --> rk["📊 deterministic rank"]
    c --> rk
    rk --> band["🏷️ listen / skim / pass bands"]
```

## Where the learning leaks out (on purpose)

- **The digest's own labels got replaced.** That weak "listen/skim" verdict now comes from these personalized bands (listen / skim / pass), and episodes I've already rated show *my* score instead of a guess.
- **The rest of the fleet hears about it.** Each rating and reason is exported (fail-soft, never blocking the chat) to the shared memory service under a `podcast-taste` topic, so the morning briefs and [weekly reviews](../README.md) can pick up the same interests.
- **A high rating pulls its neighbours up.** Rate something an 8+ and the confirmation offers similar queued episodes on the same topic, so a strong signal immediately does work.

## December: the queue was fine, the delivery was not

By December I had stopped keeping up with it. Before changing anything, I had the numbers pulled:

| What | Count |
|---|---|
| New episodes reaching the queue | about 20 a week |
| Episodes I mark as heard | about 1.4 a week |
| Nightly picks sent since mid-October | 94 |
| Of those, listened to | 7 |
| Of those, any response from me at all | 15 |

A nightly message with a 7% hit rate is not a recommendation, it is noise with good intentions. So the nightly picks are paused, and the same ranked list now shows up in two places that fit how I listen:

- **One card, on Sunday evening.** The top 10 in a single message, with **Heard**, **Rate** and **Remove** buttons beside each episode, a filter for episodes that fit a current course, and an Undo on every change. I can also call it up whenever I want.
- **A private podcast feed.** The current top 10 as an ordinary feed in my podcast app. It is rebuilt every 15 minutes, and the order changes only when the ranking does. An episode is there when I put my headphones on, which is the only moment the recommendation matters.

```mermaid
flowchart LR
    q["🎧 listen-queue"] --> s["🧠 strong model scores each episode<br/>against my own words"]
    s --> rk["📊 fixed rule<br/>90% score, 10% recency,<br/>course episodes first"]
    rk --> card["📱 Sunday card<br/>Heard · Rate · Remove"]
    rk --> feed["🎙️ private feed<br/>top 10 in my podcast app"]
    card --> why["💬 my rating + why"]
    why -. "re-score" .-> s
```

### What counts now

- **The content, never the name on it.** The show and guest averages are switched off. A show I love can publish an episode I have no use for, so the model that scores an episode is not even told which show it came from.
- **A strong model reads, a fixed rule sorts.** I had pushed AI out of the ranking because it felt arbitrary. Averages went too far the other way: they could not tell what an episode was *about*. Now the model gives each episode one score and a one-line reason, the score is stored, and plain arithmetic does the ordering. The same scores always give the same list.

### Every rating carries a comment

A bare 7 teaches almost nothing. Seven because it was long, or because I knew it all already? So when I tap a number, the bot asks what I thought, and I answer in my own words. The rating is saved either way, but the card keeps saying which ratings still owe a comment until I give one.

Removing an episode offers the same question, optionally, and the answer is read carefully. "Nothing new" is a verdict on how the subject was covered. "Already heard it" is no verdict on the subject at all. Only **Not this topic** rules out a subject.

### Does it know my taste?

Partly. For 14 episodes I could compare the score it gave beforehand with the rating I gave afterwards:

- It was off by **1.07 points** on average. Always guessing 9 would have been off by **0.71**.
- Episodes I rated 8 to 10 had been predicted at 8.1. Episodes I rated 6 or 7 had been predicted at 8.0.

So it picks subjects I like, and cannot yet tell a great episode from an ordinary one on the same subject. The sample is small, and most of my ratings are high, so I'll check again after more of them. But it shows why the comments matter: what separates a 9 from a 6 is in the words, not the number.

## The honest takeaway

The first upgrade wasn't a smarter model; it was **feedback with memory**. The second wasn't a smarter model either, even though there is one in it now. It was looking at what I did with 94 recommendations, and moving the list to where I listen. The Sunday card and the feed are brand new, so I don't yet know whether they beat 7 in 94. That is the number to check next.

---
**Next:** [23 · The fleet by the numbers →](23-the-fleet-by-the-numbers.md)

**Back to:** [README](../README.md) · **Related:** [03 The digest pipeline](03-the-digest-pipeline.md) · [15 Cross-episode synthesis](15-cross-episode-synthesis.md) · [04 Memory](04-memory.md)
