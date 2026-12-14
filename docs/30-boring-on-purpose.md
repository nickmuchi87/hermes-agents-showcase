# 30 · Boring on purpose: the autumn the fleet grew up

Between August and December the fleet went from about 80 scheduled jobs to about 135. Very little of that growth is visible to me as a user, and that is the point of this chapter. Most of it is the unglamorous work that turns a clever personal project into something I can leave alone for a week: a real scheduler, version control, tests that run somewhere safe, rules checked by a machine, and a way to tell whether the bots did what they said.

None of it is AI. All of it is why the AI is tolerable.

---

## 1. Off the crontab, onto real timers

The helpers that live outside the agent scheduler used to be lines in the server's plain crontab. That worked until it did not: a crontab has no timeouts, no record of what failed, and one clock.

Every one of those lines is now a proper system timer with its own unit, a time limit, and a log. Two things fell out of the move:

- **The daylight-saving chore is gone.** The timers and the agent scheduler both run on my local clock now. Twice a year I used to shift every clock-sensitive job by hand, with a checklist job to remind me which ones. That job is retired.
- **A hung job cannot run for ever.** Each timer has a limit sized to its job. One morning in December a diagnostic command I had started and forgotten ran for half an hour, held twenty-odd gigabytes of hidden disk and filled the server ([failure 10](11-when-it-goes-wrong.md)). The lesson was the same one, applied to me: nothing open-ended runs without a timeout.

## 2. The fleet is in version control, including the prompts

Every lane's scripts, job definitions and "job description" files are snapshotted into one git repository every hour. A deliberate change is committed with a message. Anything that changed *without* one is committed as "changed outside a deploy", and if it touched code, prompts or schedules I get a message.

That alert exists for one reason: agents can edit files. If a bot ever rewrites its own instructions, I want to read the diff the same hour. In practice the alert has mostly caught me, deploying in the wrong order. Between late August and mid-December the repository recorded about 800 commits, a little over 300 of them deliberate deploys.

One early lesson in noise: the first week of hourly snapshots looked alarming, dozens of "changed outside a deploy" commits. Almost all of it was the scheduler writing each job's last-run status into the same file as its definition. Stripping those fields from the snapshot took the count from frightening to boring, which is where an alert has to live to be read.

## 3. Tests that run where they cannot hurt anything

The fleet's tests had grown up beside the code, on the live server, and some of them wrote into live folders. Running "all the tests" was therefore something nobody did.

Now one command runs every lane's test files inside a sandbox: **no network, and a read-only view of the disk.** The first full run found two tests that had been silently stale for weeks, and a handful that only passed because they could write to the real lane. A deploy script runs that suite first and refuses to record a deploy if it fails.

The first version of the sandbox was not actually read-only where it mattered; a second reader caught that the same day. (This is a pattern. See [chapter 26](26-the-filing-clerk.md) on tests that could never fail.)

## 4. Rules, checked as rules

Example-based tests answer "does this input give this output?" The bugs that hurt in this fleet are not like that. They are of the form *"a bill is never dropped"* or *"the same email never creates two tasks"*, and they break on an input nobody thought to write down.

So the pieces of code that hold the fleet's hard rules (the [task door](28-the-door.md), the list of who we pay, the money forecast, due-date and timezone parsing, a few more) now have **property tests**: each test is a rule in plain words, and a library throws hundreds of generated cases at it looking for a counter-example.

Two things make this more than a slogan:

- **Mutation.** A second script breaks each rule on purpose, one at a time, in a copy of the code, and expects a test to fail. If a rule can be deleted and nothing goes red, the test was decoration. About 140 deliberate breakages are tried; all are caught. That number was *not* 100% the first time an independent reviewer looked: they found 29 the suite had missed.
- **It runs every night, by itself.** A timer copies the live code to a temporary folder, runs the rules there, and records a pass. A morning job is silent on a pass and, on a failure, names the broken rule in plain words. If a covered file changes and the rules have not passed against the new version, a check flags it.

On day one the property tests found real bugs in code I believed was finished: an account number that disappeared when a year was typed beside it, and a held task that would wait for ever if the message service was down.

One embarrassing lesson, kept here on purpose: I once chained the test run to the deploy with a pipe that hid the test's exit status, and deployed on a red run. **Gate on the test's own exit code, not on the last thing printed.**

## 5. Did the bots do what they said?

The oldest complaint about the fleet, in my own words from September: *why do I keep getting things repeated, and tasks not closed?* Two jobs now measure exactly that, instead of my noticing it.

- **The repeat detector** compares what each lane told me today with the previous three days and with everything already settled, and counts repeats and contradictions.
- **The follow-through check** runs after each brief and sweep. It gathers everything the family and MBA bots said to me in the last day, the open tasks, the calendar and the course platform, and asks a strong model one question: *what was said that never became a task or a calendar entry, and what is on the list with the wrong date?* Then ordinary code checks every proposal: the quote must be word-for-word from a real message, the date must parse and be in the future, it must not duplicate anything open or recently closed, and platform-sourced dates are never moved. It applies at most five fixes a run and reports the rest. It never closes, reopens or deletes.

Its first false alarm was instructive. It told me a task "did not exist". I had closed it two hours earlier, and the check only looked at open tasks. It now reads recently closed ones too. A checker needs the same care as the thing it checks.

## 6. Smaller things that mattered

- **A disk alarm** at 85% and 92%, after discovering the only thing watching the disk was my hosting provider's email.
- **A health file from the second server.** The fleet's main server cannot log in to the smaller second one, by design. So the second one publishes a small health file and an ops job reads it. That exists because its disk reached 99% and two weekly backups failed, and both facts were written only to logs nobody read.
- **An external monitor that follows the schedule.** Each job pings an outside service when it runs. When a job was rescheduled, its expected time on the monitor was not, so every run looked late and then recovered: 365 down/up alerts in a week, from 22 stale schedules. The relay now pushes a job's schedule to the monitor whenever it changes.

## The bill for all this

I do not have a clean number, and I would rather say that than invent one. The property tests, sandbox and timers cost nothing to run. The follow-through check is the one new recurring model cost, eight short calls a day to a strong model. The larger cost was my evenings.

What I got for it is specific: I stopped being the fleet's monitoring system. In August, if a job quietly stopped, I found out when I missed its output. Now something else notices first, and most mornings the ops lane has nothing to say.

## Takeaways

- Growth in an agent system should be mostly *non*-agent. If your job count doubles and your model bill doubles with it, you are adding the wrong things.
- Put the prompts in version control and alert on unexplained change.
- Write the rules down as rules, then try to break the tests, not just the code.
- Measure the complaint. "It keeps repeating itself" became a daily count, and a count can go down.
- Have someone else read it. Almost every item above was wrong in its first version, and a second reader found it.

---

**Next:** [01 · What is an agent? →](01-what-is-an-agent.md) (back to the start)

**Back to:** [README](../README.md) · **Related:** [09 The ops lane](09-the-ops-lane.md) · [17 The fleet that fixes itself](17-the-fleet-that-fixes-itself.md) · [21 Evals as tripwires](21-evals-as-tripwires.md) · [28 The door](28-the-door.md) · [11 When it goes wrong](11-when-it-goes-wrong.md)
