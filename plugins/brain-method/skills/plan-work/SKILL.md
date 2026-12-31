---
name: plan-work
description: Use when the user asks to plan something, or a request has several steps, more than one session, other people or a deadline, before starting the work.
---

# Plan work

Write a plan someone else could pick up cold. For a job that fits in one sitting, a few lines in the chat are enough; don't create a file.

1. **Read first:** the brain's status, decisions and lessons on this subject. Don't reopen a decision without new facts.
2. **Say what done looks like,** as something you can check: a file that exists, a number that matches, a person who confirmed.
3. **Work back from the deadline.** Include notice periods, reviews and other people's time.
4. **Split into steps** that each end in a result you can check. Put the riskiest or least known step first.
5. **Write it** in `_ai/plans/<name>.md`:

```
# <Name>
Goal and why: <one or two sentences>
Done when: <the check>
Deadline: <date, and what sets it>
Not included: <what someone might expect but won't get>

| Step | Result to check | Who | By |
|---|---|---|---|

Risks: <what could break it, and the early sign>
Decisions needed: <each with options and a pick>
```

6. **Put it in the memory:** add only the next one or two steps and the decisions as items (`brain.py add`), with the plan's path in the note. Set the `resume` line. The plan holds the rest.

Start on the steps that need no approval. When facts change the plan, edit the plan and say what changed. When it is done, check it against "Done when", not against the steps.
