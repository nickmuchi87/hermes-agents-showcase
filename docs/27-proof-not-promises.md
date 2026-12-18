# 27 · Proof, not promises: tasks that close themselves, carefully

[Chapter 16](16-the-chief-of-staff.md) introduced the chief of staff: a layer that tracks tasks and goes looking for evidence that each one got done. That chapter called evidence "a heuristic, not proof", and it was right to. This chapter is what happened when the heuristic was wrong in a way that mattered, and how the fleet now closes tasks on its own without my having to trust it blindly.

The goal is simple to state. **The list should show only what is still outstanding.** If I paid the bill, replied to the teacher or submitted the paper, I should not have to come back and tick a box, and I should not be asked about it again.

---

## The close that was wrong

In November the MBA lane closed an assignment I had not submitted.

The professor had left a comment on the *missing* submission. The learning platform sends that as a notification titled, roughly, "submission posted: grade changes and new comments", and records the item in a state called "graded". The morning mail sweep read the email as "graded, so done" and closed the task. Two hours later the platform reconcile agreed, because its own rule counted "graded" as submitted.

Two independent checks, both wrong, for the same reason: each accepted a word that *sounds* like proof. I submitted that afternoon, on time, only because I happened to look.

Three rules came out of it:

1. **Only a submission timestamp closes course work.** "Graded" counts only when a submission time exists beside it.
2. **An unattended job cannot mark course work done unless the platform agrees.** The scheduler sets a marker on its own runs; the "done" tool sees the marker and refuses without a matching submission. My own "done" in chat is never second-guessed.
3. **The mail sweeps may add, never close.** A model that reads an inbox is good at noticing things and bad at being the last word.

## What counts as proof now

There are four kinds of evidence, each with its own closer, and each closer is a short script with a model inside it and a rule around it.

```mermaid
flowchart TB
    subgraph ev["evidence"]
        direction LR
        e1["📥 a confirmation email<br/>'payment received',<br/>'booking confirmed'"]
        e2["↩️ my own reply<br/>I had the last word<br/>on the thread"]
        e3["📤 mail I sent<br/>a new message that<br/>does what the task asked"]
        e4["🎓 a submission timestamp<br/>on the learning platform"]
    end
    ev --> judge["🧠 a model reads it:<br/>does this prove THAT task is done?<br/>quote the words that prove it"]
    judge --> rule{"⚙️ the rule checks<br/>the quote is really there,<br/>names the task,<br/>is newer than the task"}
    rule -->|passes| close["✅ close, then tell me<br/>with an Undo button"]
    rule -->|fails| open["stays open"]
```

- **A confirmation email.** Every 15 minutes a job reads new mail, and a model is asked whether a message proves one of the open tasks is done. It must return a quote. The script then checks the quote is actually in the email. A summary of the email is not a quote.
- **My own reply.** A "reply to…" task carries the email thread it came from. When I have had the last word on that thread, the task is done. No model is needed for this one.
- **Mail I sent.** Sometimes I answer in a fresh email instead of replying. The sent-mail check covers that, with the tightest rules of the four: the task must be about sending something, the quote must be at least a few words long, the email or its subject must share a word with the task's title, and the email must be newer than the task.
- **A submission timestamp**, as above.

And one thing that never closes on email evidence: **a task to pay money**. A "payment received" email from the right company can close a bill. An email *I* sent that mentions a payment cannot. The cost of being wrong is different, so the rule is different.

## Undo has to stick

An automatic close that I cannot reverse is worse than no automatic close. Every close message carries an **Undo** button. Tapping it reopens the task.

The first version of Undo had a quiet flaw: the evidence was still sitting in the inbox. Thirty minutes later the closer would read the same email, reach the same conclusion and close the task again. So Undo now also writes down *which message* I rejected, per task, and every closer checks that note first. The same email can never close that task twice, including in the once-a-day pass that runs on different code.

The general lesson: **a correction is data, and it has to be stored where the thing that made the mistake will read it.** ([Chapter 25](25-the-corrections-loop.md) is the same idea applied to the model's instructions.)

## One list that stays true

The fleet sends one "Today" message each morning: the open items from the family and MBA lists, numbered, each with a button. The trouble with a morning message is that it goes stale by lunch.

So the small program that listens for button taps also checks the task lists every two minutes. When a task in this morning's message has been closed anywhere else (by a tap in another chat, by an email, by the learning platform) it edits the message in place and moves that item under "Handled", marked "done (from email)" when email was the proof. I can glance at one message at any time of day and it is right.

## The bills that come back every month

The first version closed one-off tasks only. Rent, power and gas are *standing* bills: rows that never close, and move to their next due date when I pay. The closer never offered those rows to the judge. One morning in December I paid three bills, the receipts arrived, and nothing was ticked. Three changes followed.

- **A receipt moves a standing bill on.** When the receipt shows the amount the bill states, the bill rolls to its next due date, the same result as me saying "done". The guard that stops a bill being rolled twice by hand also counts a roll made from a receipt. Undo puts the old date back.
- **One bill paid in parts.** A pay-later provider sent two receipts, 36 minutes apart, for one bill. Emails from the same sender with the same subject, inside a day, that each say a payment arrived and together add up to the bill, close it once. An email can be a part of only one bill.
- **A bill that states no amount.** It closes only when the quote is the biller saying the payment arrived and the task names that biller. "Your payment is scheduled" is not that.

Then there was the amount itself. A new gas bill came in at less than half the previous one. The standing row still showed the old figure, so the receipt for the new figure could not match. The bill-email guard now reads the amount a new bill states and copies it onto the standing bill, and tells me in one line. It does this only when the email names one account number, one open standing bill carries that number, and the email states one labelled amount. Anything less clear changes nothing.

Where it writes mattered as much as what. A standing bill's amount is owned by a list file, and a morning job copies that list over the task store. My first version changed the task store only, so the new amount would have been gone by 06:00. The guard now writes the list first. It is the Undo lesson again: **store the correction where the thing that will overwrite it reads.**

Two more things from that day:

- **A second reader earns its keep.** I had a second model review the change with only the code in front of it. It found nine real defects. The best one: a reminder for the *rest* of a bill ("your next payment of X is due") was counted as the second part of a split payment, because the remaining balance is, by arithmetic, exactly the total minus the part paid.
- **Read the contract before changing the list.** The power bill was listed as monthly, and a "missing" November bill looked like a problem. The contract summary in the inbox said bills come every three months. The list was wrong, not the retailer. Checking took one search; I want the bot to do that search itself before it asks me.

## How strict is too strict?

A judge that never closes anything is useless, so I checked. Over two weeks the confirmation judge read 192 emails and said "not done" to 188. That sounds harsh until you read them: 178 were newsletters and unrelated mail, and the one real miss in the sample was a bug in the code around the judge, already fixed. The judge was not too strict. Its *search* was too broad, which costs a little money and no accuracy.

That check took ten minutes and replaced an argument I would otherwise have had with myself for a month.

## What it still cannot see

- **Anything that leaves no email.** A bank transfer, a web form, a phone call. Those tasks stay open until I tap Done.
- **Standing bills are one day old.** The roll from a receipt has happened once for real (the rent). The amount copy has not yet met a real new bill.
- **The newest paths are tested, not proven.** The reply and sent-mail closers, the sticky Undo and the self-editing Today message went live in December with a few dozen automated checks each. At the time of writing, no real task had yet been closed by the newest two. I will know they work when they have been wrong once and the Undo held.

## Takeaways

- A word that sounds like proof is not proof. Decide what the real signal is (a timestamp, a quote, the last word on a thread) and accept only that.
- Let the model propose and a rule decide. The rule is where you put the things that must never happen.
- Make every automatic action reversible, and make the reversal remembered.
- Different stakes, different rules: money is closed only by the other side's confirmation.

---

**Next:** [28 · The door →](28-the-door.md)

**Back to:** [README](../README.md) · **Related:** [16 The chief-of-staff](16-the-chief-of-staff.md) · [06 The schedule](06-the-schedule.md) · [11 When it goes wrong](11-when-it-goes-wrong.md) · [25 The corrections loop](25-the-corrections-loop.md)
