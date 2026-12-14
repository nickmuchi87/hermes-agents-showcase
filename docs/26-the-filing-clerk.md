# 26 · The filing clerk: the newest lane, and the tests that could never fail

Every other lane in this repo reads the world and tells me about it. The newest one, which went live in August 2026, does something humbler and in some ways harder: **it files things.** Specifically, it sweeps my personal inbox for the paperwork that matters at tax time, works out what each document is and whose it is, and puts a copy in the right folder, every day, without being asked.

It is the fourth content lane (the "admin" lane, `tax` in the job tables), it has its own Telegram bot, and it is deliberately the most boring agent in the fleet. This chapter is about why boring was hard, and about the one lesson from building it that I now apply to everything else: **nine of its tests were green and could not fail.**

---

## What it does

Once a day the lane looks at the last few days of email, keeps only the messages with attachments, and runs each attachment through a short pipeline:

```mermaid
flowchart LR
    mail["📨 personal inbox<br/>attachments only<br/>(since last run)"] --> ex["extract text<br/>PDF · scanned PDF · spreadsheet · Word"]
    ex --> red["redact<br/>card + account numbers"]
    red --> cls["classify<br/>what is it? whose is it?<br/>which year?"]
    cls --> reg{"does it resolve<br/>against the registry?"}
    reg -->|yes| file["📁 file to Drive<br/>entity / year / category"]
    reg -->|no| rev["🗂️ review queue"]
    file & rev --> led[("🗃️ ledger<br/>one row per document")]
    led --> bot(["🤖 admin bot<br/>'filed 3, 1 to review'"])
```

- **Extract.** Text PDFs are read directly; scanned ones go through OCR; spreadsheets and Word files are unzipped and their XML read. No new libraries were added to the shared runtime to do any of this, which was a constraint I set on purpose: the fleet shares one Python environment, and a paperwork lane is not a good enough reason to risk the briefs.
- **Redact before the model sees it.** Card and account numbers are stripped from the extracted text *before* classification, so the model that decides "this is a bank statement" never holds the account number. (This is the boundary described in [24 · What the agents can and cannot see](24-data-boundaries.md).)
- **Classify against a registry, not free text.** The model is asked what the document is, whose return it belongs to, and which financial year. But "whose" is resolved against a small hand-written registry of people, properties and entities, with their aliases. A document the registry can't place goes to **review**, never to a default.
- **File, ledger, ping.** A copy lands in a Drive folder tree (entity, then year, then category), a ledger row records where it went and why, and the bot sends one line: how many filed, how many to review.

It is an island by design. It shares no memory with the other lanes, reads one mailbox, writes one folder. Its only two-way link is me: the review queue is how a misfiled document gets corrected.

## The first real run

The lane backfilled twenty-five months of email before going daily. The honest numbers from that run:

| | |
|---|---|
| attachments examined | 3,679 |
| filed | 138 |
| sent to review | 302 |
| skipped as not tax-relevant | 3,014 |
| duplicates of something already filed | 225 |
| failed | **0** |

Zero failures is the number to be suspicious of, and I was. Three of the things it got wrong in that run are the most useful part of this chapter.

## Three ways the clerk was confidently wrong

**1. One property, two names, two folders.** The rental property had changed address format at some point (the same house, one older and one newer way of writing it). The registry had them as two entities, so two documents went to a folder of their own while seventy-one went to the other. Fix: one entity, the old name as an alias. The general lesson is that registries need **aliases from day one**, because the world spells things more than one way.

**2. The company whose registered office is the rental.** A family company exists that holds no assets and only ever files compliance paperwork. Its registered office address is the rental property. So the regulator's annual review notice, which names that address, resolved to *the property*, and the clerk filed corporate paperwork under the rental with complete confidence, because in the registry a resolved address outranks everything else. Fix: companies are their own kind of entity, kept deliberately separate from properties, and the longer, more specific alias wins a tie. The general lesson: **"authoritative" fields are where the worst misfiles come from**, precisely because nothing downstream questions them.

**3. The field that was an unconstrained string.** The model's answer to "whose return is this?" was stored as whatever text the model produced. Three hundred and sixty-six of twelve hundred ledger rows held something other than a declared taxpayer: variations, first names, and in one case a whole sentence describing the household. Some of that reached the Drive *filenames*. And the registry's list of valid taxpayers, it turned out, had been loaded by nothing since the lane was built. Fix: the answer is normalised against the registry, and an unplaceable name goes to review. Critically, it does **not** default to me: defaulting silently would have destroyed the very signal that made those 366 rows findable.

## The nine green tests that could never fail

This is the part I'd keep if I had to throw the rest away.

The lane shipped with 236 tests, all passing. Reviewing the build afterwards found **nine tests that would still pass if the behaviour they were named after were deleted.** Two of them were hiding bugs I'd call critical. Every one lived in a suite that was fully green, which is the whole point: a green suite tells you nothing about the tests that can't go red.

They had three shapes:

- **The fixture was cleaner than production.** The card-redaction test built its input with a library call that always pads its output. Real email attachments don't always. Unpadded input raised an exception for two out of every three possible lengths, which means the sweep would have **silently dropped most attachments and reported success**. The controller's own probe had the identical blind spot, because the same person wrote both from the same mental model.
- **The test asserted one layer below the bug.** A privacy wall that keeps one family member's mail from being read by the lane was tested with bare email addresses. Real mail arrives as `Name <address>`. The wall never fired in production, and the mail it should have stopped was then waved through by a sender allowlist further down.
- **The test couldn't distinguish old from new.** Several tests padded their text past a threshold so generously that they passed under both the old behaviour and the new one, and so proved nothing about the change they were written for.

The fix was mechanical and it's now a standing step: for every test that guards something important, **delete or break the behaviour and confirm the test goes red.** If it stays green, it was a test that could not fail, and it was worse than no test, because it was telling you a story. (This is a cousin of the lesson in [21 · Evals as tripwires](21-evals-as-tripwires.md): an eval that scored empty output as a pass. Both are the same mistake, measured from different sides.)

## And one failure that had nothing to do with the code

For its first eleven days the daily job **never ran**, and everything said it would. The job was registered, enabled, scheduled, with a next-run time in the file. What didn't exist yet was the lane's always-on process (its gateway), because the lane was new and I'd registered the job before wiring the service. A job in a lane with no gateway is `enabled: true, state: scheduled`, and silently never fires. Nothing was broken, so nothing alerted. The [ops lane](09-the-ops-lane.md) didn't catch it because the ops lane's list of lanes to watch didn't include this one yet. Writing this chapter is what surfaced that gap, and closing it was its own small lesson: the "list of lanes" I thought lived in three monitoring scripts turned out to be copy-pasted into ten places across nine, because nothing had ever forced them to share one roster. All ten now include this lane, verified live on the readiness board.

The lesson generalises past this fleet: **"scheduled" is a statement about a file, not about the world.** The check that would have caught it is the dull one, `last_run_at` is null and the job is three days old.

## Why it's worth a lane

A filing clerk doesn't sound like an AI project, and mostly it isn't one: the model does one narrow judgement call per document, everything around it is deterministic, and the interesting engineering was in the registry, the redaction, the review queue and the tests. But that is exactly the shape of agent I now trust most. It reads a lot, decides a little, writes to places I can inspect, and tells me once a day in one line what it did. The briefs are more impressive. This one I'd miss first.

---

## Four months on (December 2026)

The lane is still an island and still boring, but it is no longer one job.

- **The guard that a rule could not be.** In October the admin bot, trying to be helpful, wrote straight into its own ledger with hand-made database commands and skipped a year of loan statements as "not ours". It had gone by the mailing address on the statements, which was an old address. Its instructions already said not to do this. So the rule moved out of the instructions and into a hook: the bot's tools now physically cannot write to the ledger or move files in the Drive folder except through the one audited command, and that command refuses to skip a document that carries a registered account number unless I say so. **A rule in a prompt is a request. A hook is a rule.**
- **It works its own review queue.** The first version sent everything it could not place to me. Now a second step opens each queued document and decides what it can *prove*: it may file one only if the text contains the category words, an entity the registry recognises, and a written date; it may call something a duplicate only if both documents share a reference number. The model is never allowed to decide whose return a document belongs to. Anything short of that becomes one plain question to me.
- **It can look at pictures, a little.** Marketing banners attached to emails used to become "please send a legible copy" questions. A vision model now looks at image attachments that have almost no text; a picture is skipped, anything with real writing on it is transcribed, redacted and sent down the normal path.
- **A nightly reconcile** compares the ledger with the folders and is silent when they agree, a monthly job prints a rental check only when one is due, and once a year the lane assembles the pack for the accountant.

The count the bot reports is now computed by a command, not by the model. Twice it had told me "nothing in review" while a document sat in the review folder. Counting is not a job for a language model.

---

**Next:** [27 · Proof, not promises →](27-proof-not-promises.md)

**Back to:** [README](../README.md) · **Related:** [06 The schedule](06-the-schedule.md) · [09 The ops lane](09-the-ops-lane.md) · [11 When it goes wrong](11-when-it-goes-wrong.md) · [21 Evals as tripwires](21-evals-as-tripwires.md) · [24 What the agents can and cannot see](24-data-boundaries.md)
