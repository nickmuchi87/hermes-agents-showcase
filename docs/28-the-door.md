# 28 · The door: a task has to earn its place on the list

For its first year the fleet had a simple view of tasks: if a model reading my email thought something looked like a to-do, it became one. That is generous, and generosity is how a task list dies. By November the MBA list had been dismissing more tasks than it completed: about 156 dismissed against 110 done in thirty days. Most of what the bots asked me about was noise they had made themselves.

This chapter is about the fix, which was not a smarter model. It was a **door**: one place every new task passes through, with a rule about who may walk straight in.

---

## The three ways a list rots

1. **Twins.** An assignment exists on the learning platform. Then the professor emails about it, and a second task appears with a slightly different title. Then a document scan finds it in the syllabus, and there is a third. Each has its own due date, and they disagree.
2. **Wrong dates.** An email says "Wednesday 11:59pm Eastern". I live a long way from Eastern time. The extractor was given the subject line and a snippet, with no idea what today was or which timezone I was in, so it wrote Wednesday. For me that deadline is Thursday.
3. **Things that were never mine.** A course I am not enrolled in. An advert that mentions an "offer ending Friday". A reminder to vote, for days after I had voted.

Patching these one at a time did not work. I said so, bluntly, after the third round: *these issues keep happening.* The bots should not need a patch per incident.

## One rule about where a task comes from

The door sorts every new item by **source**, before it reaches the list:

```mermaid
flowchart TB
    new["a new item"] --> src{"where did it<br/>come from?"}
    src -->|"me, in chat"| inn["✅ straight in"]
    src -->|"the platform of record<br/>(course work)"| inn
    src -->|"an email, or a scan"| q{"does the list<br/>already have it?"}
    q -->|"yes"| att["📎 attach as a note<br/>never a second task,<br/>never a new date"]
    q -->|"not my course"| drop["dropped"]
    q -->|"no"| hold["⏳ held"]
    hold --> ask["📱 'Track this?'<br/>Track / Ignore buttons<br/>up to 5 per message"]
    ask -->|Track| inn
    ask -->|Ignore| forget["remembered,<br/>not asked again"]
```

- **What I say always wins.** If I tell a bot to add something, it is added. My edits are never overruled.
- **Course work exists once**, as the platform's own row. An email about the same assignment attaches to that row as a note. It can never create a twin and never move the date.
- **Everything a model found in an email is held**, and I am asked with two buttons. One message carries at most five items, so it takes a few seconds.

The date problem got its own fix at the same place: the extractor is now told today's date, the date each email was sent, and one rule in plain words: a deadline is a date *where I live*, and end-of-day on the other side of the world is tomorrow.

## The family door is not a copy

The obvious next step was to give the family lane the same door. I asked for exactly that. A reviewer (a second model, told to break the design before it shipped) showed that the same rules would lose real household tasks:

- most **bills** would be held and wait for a tap,
- an unanswered item would be **dropped after three days**,
- a fuzzy "already have it" match would drop a dentist appointment for one child as a duplicate of the other child's,
- a job done last month would block the same job this month.

For course work, holding things back is safe, because the platform of record still has every real deadline. A household has no platform of record. So the family door **fails open**:

| | MBA door | Family door |
|---|---|---|
| A bill or official deadline | n/a | goes **straight in** |
| I do not answer for three days | the item is dropped | the item is **added**, and I am told |
| Asked once, and due tomorrow | waits | **added** after a few hours |
| "Already have it" | similar titles match | only the same title, or the same email thread |
| I tap Ignore | remembered | the thread for good, the title for 30 days |

Same idea, opposite default. **A gate should fail toward the cheaper mistake**, and which mistake is cheaper depends on what stands behind the gate.

## What reviewing it twice found

The family door was reviewed again after it went live, by two fresh reviewers, and they found real bugs in the first version. Three are worth naming because they are the kind I would not have found by reading my own code:

- The "silence adds the task" rule depended on the question having been *sent*. If the message service was down, nothing was ever asked, the clock never started, and a held item waited for ever. The add now happens first and does not depend on the message.
- An advert that mentioned money was being treated as a bill, because the word list was too friendly: "account", "statement" and "notice" appear in half of all marketing mail.
- A damaged waiting-room file was silently replaced by an empty one, which would have dropped everything held. It now refuses to continue instead.

After that round the rules were written down as [property tests](30-boring-on-purpose.md): not "this example gives this answer" but "a bill is never held, whatever else is in the email."

## Did it work?

The honest answer is "partly measured". The door logs every verdict to a file, so the question can be answered later with real numbers. What I can say now is narrower: the twin and wrong-date complaints stopped, and the morning list is short enough that I read all of it. I have not yet gone back to count dismissed-versus-done for the months since, so I am not claiming a number.

## Takeaways

- A task list is a queue with an entrance. If the entrance is open to anything a model notices, the list fills with the model's noticing.
- Sort by **source** before content. Who is saying it is a stronger signal than what it says.
- Do not copy a gate from one domain to another. Ask what is lost when it wrongly says no.
- Get a design broken by a second reader before it ships, and again after.

---

**Next:** [29 · From nudging to doing →](29-from-nudging-to-doing.md)

**Back to:** [README](../README.md) · **Related:** [16 The chief-of-staff](16-the-chief-of-staff.md) · [27 Proof, not promises](27-proof-not-promises.md) · [30 Boring on purpose](30-boring-on-purpose.md) · [21 Evals as tripwires](21-evals-as-tripwires.md)
