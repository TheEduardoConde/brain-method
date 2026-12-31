---
name: startup
description: Use when the user says startup, let's get started, where are we, where did we leave off or what's next, or begins work that depends on earlier sessions in this folder.
---

# Startup

Give the person one short briefing they can act on after reading only its top.

## Gather, without narrating

1. Read `AGENTS.md`.
2. If `_ai/state.json` exists, run `python _ai/tools/brain.py status`, then `python _ai/tools/brain.py check`.
   If it doesn't, read the status, handoff or open-work files that `AGENTS.md` names. If there are none, say no earlier session was recorded and offer `create-brain`.
3. Get today's date from a tool. Compare every saved date with it.
4. Test the first "Pick up here" line against the files when that is cheap. A saved note is a claim, and the world may have moved.

Load a topic or plan file only when the person picks that work. Startup changes nothing: if `check` finds a problem, report it.

## Write the briefing

Use these parts in this order. Leave out a part that has nothing in it.

```
**<Weekday, Month D> | <brain name>**
<One sentence: the load, and where to start.>

**Pick up here**
- Where we left off: <the real state>
- What changed: <only when a date passed or the files disagree with the note>
- Next step: <one action, with its file or command>
- Need from you: <the one thing that unblocks it>

**Decide**            numbered, each with options and the recommendation
**You do**            soonest or late first
**I can do now**      work that needs only a "go"
**Waiting on others** who, since when, when to chase

Proof: <what was read and run; what was not checked>
```

Mark anything overdue or due for a chase, with its date. Keep every open item and every id. With more than about 12 items, list the late, critical and this-week ones in full, and give a count by topic for the rest.

If a resume line names work the AI can continue, end by offering to start it. Then stop and wait.
