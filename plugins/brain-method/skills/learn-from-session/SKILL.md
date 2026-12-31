---
name: learn-from-session
description: Use when the user corrects the AI, says that went wrong, asks what did we learn or how can we work better, or when the same problem or manual step comes back.
---

# Learn from the session

Turn what just happened into a small change that lasts.

1. **Find the evidence.** Look for corrections, rework, repeated instructions, questions the files already answered, and claims that turned out wrong. Quote or count them. No evidence, no lesson.
2. **Find the cause,** not the slip: a rule that didn't exist, one nobody loaded, two that disagree, missing context, or a check that was skipped. If the AI caused it, say so.
3. **Look in `_ai/LESSONS.md` first.** Already there: `lesson --again L2 --evidence "..."`. New: `lesson "..." --evidence "..." --fix "..."`. Write it so it helps on a different task next month.
4. **Choose the smallest fix that will hold:**

| Seen | Do |
|---|---|
| Once | Record it. Change a rule only if the mistake was costly |
| Twice | Propose a fix |
| Three times or more | Propose a script, a check or a skill |

   Prefer, in this order: delete or merge something, automate a check, change one line in `AGENTS.md`, add a skill. If a rule was there and got skipped, find out why before writing it again in stronger words.
5. **Propose it like this,** at most three, best payoff first:

```
1. Change: <the smallest edit, and where>
   Why: <evidence, and what caused it>
   We'll know it worked when: <number or event, and date>
```

Apply a fix after the person agrees. A correction they gave as a standing rule ("always", "never", "from now on") is already a yes: write it under "Rules of this brain" with the date and reason.

Also notice what went well, and keep it: a prompt, an order of steps or a format that got a fast yes is a lesson too.
