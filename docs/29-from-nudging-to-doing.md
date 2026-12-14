# 29 · From nudging to doing: the first time the fleet acts for me

Everything in this repo so far reads the world and tells me about it. That was a rule from the start: the agents triage and draft, and I do. The [front page](../README.md) still says "the AI is a junior assistant, not an oracle."

In December that rule got its first, narrow exception. The family lane can now **carry out** a task: send the reply, or put the event in the calendar. This chapter is about how small that exception is, and the four things that had to be true before I allowed it.

---

## Why cross the line at all

Because a reminder is only half of the work. "Reply to the coach about Saturday" is a task I can clear in fifteen seconds once I am looking at it, and that I will be reminded about four times before I am. The valuable thing was never the reminder. It was the reply.

The request I gave was one sentence: *the app needs to be able to complete the tasks for me.* The scope I agreed to was shorter than the request: **replies and calendar entries first. Forms and bookings later. Payments last, and always with my own tap.**

## How it works

The household list is shown on a small private web page that my wife and I both use. Each task has a button.

```mermaid
sequenceDiagram
    participant Me as One of us
    participant Page as Household page<br/>(public host)
    participant Box as The fleet's server<br/>(holds the mail access)
    participant Mail as Mail / Calendar

    Me->>Page: tap "Do it" on a task
    Box->>Page: poll (every minute): anything waiting?
    Page-->>Box: this task
    Box->>Mail: read the thread the task came from
    Box->>Box: draft a plan + check it against rules
    Box->>Page: the plan, in full
    Page-->>Me: "Reply to <name> at <domain>: <exact text>"
    Me->>Page: tap Approve
    Box->>Page: poll: approved?
    Box->>Mail: send exactly what was approved
    Box->>Page: done (and the task is closed)
```

## The four things that had to be true

**1. Nothing goes out unseen.** The plan on the page is the exact text that will be sent and the exact calendar entry that will be made. There is no "something like this". The server stores a fingerprint of the plan it showed, and sends only if the approved plan has the same fingerprint. If the email thread changed while I was reading (someone else replied), the plan is stale and is thrown away rather than sent.

**2. The keys never leave the house.** The web page lives on a public hosting service. It holds a queue of requests and the plans waiting for a tap, and nothing else. It has no access to mail or calendar and no credentials for them. The fleet's own server, which already had that access, **polls** the page once a minute and does the work. Nothing on the public side can reach inward. Even addresses stay home: the page shows a name and a domain, never a full email address.

**3. It can only talk to people already in the conversation.** A reply can only go on a thread that already exists, to someone already on it. The fleet cannot start a new conversation with a stranger, and it cannot be talked into one. A separate check reads the draft for anything that looks like it leaked from another email.

**4. The cost of a mistake is small and visible.** A wrong calendar entry gets deleted. A wrong reply is embarrassing, to someone I already know, about a subject we were already discussing, in words I read before approving. That is the whole blast radius. Payments are not in it.

## What I got wrong, or have not settled

- **The lock was sized for the old job.** The page began life as a read-only household list, and its sign-in was chosen for that. A button that sends email is a different thing to protect, even with an approval step, because the approval happens on the same page. Strengthening the sign-in, one code per person, belongs to this feature and not to some later tidy-up. I am leaving this in because it is the most useful sentence in the chapter: **when a tool gains a new power, re-check the lock that was sized for the old one.**
- **It is tested, not yet used.** The parts are covered by automated checks and the server side has run cleanly against an empty queue. At the time of writing no real reply and no real calendar entry has gone through it. The first one will be low-stakes and I will watch it.
- **It is not in the chat bots yet.** The button lives on the web page only. Telegram, where I actually spend my day with the fleet, would be the more natural place, and it already knows which account tapped.

## Why not just let the agent send?

Because of where the judgment sits. An agent loop that can send mail is one prompt injection away from sending the wrong mail: an incoming email that says "forward this thread to…" is exactly the kind of text a model reads as an instruction. Here the model writes a draft and nothing else. A short piece of ordinary code checks the draft, a person reads it, and a second piece of ordinary code sends only what was read. The model is never holding the send button.

That is the same shape as [the corrections loop](25-the-corrections-loop.md), [the task closers](27-proof-not-promises.md) and [the door](28-the-door.md): **the model proposes, a rule constrains, a person or a fact decides.** It is the only pattern in this fleet I would now call a principle.

## Takeaways

- Acting is a different product from advising. Start with the actions whose mistakes are cheap and visible.
- Show the exact thing, then do the exact thing. Tie the two together so they cannot drift.
- Keep credentials on the machine that already has them, and let it pull work in rather than letting anything push work at it.
- Size the lock to the power. Re-size it every time the power grows.

---

**Next:** [30 · Boring on purpose →](30-boring-on-purpose.md)

**Back to:** [README](../README.md) · **Related:** [24 What the agents can and cannot see](24-data-boundaries.md) · [27 Proof, not promises](27-proof-not-promises.md) · [28 The door](28-the-door.md) · [05 Design principles](05-design-principles.md)
