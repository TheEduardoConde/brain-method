---
name: closeout
description: Use when the user says closeout, close out, save this, wrap up or done for today, or when a work session ends with decisions, open items or lessons that the next session needs.
---

# Closeout

Save what this session did, so the next one starts mid-stride. If it isn't in the files, it is lost.

**You are the authority only on this session's work.** Other sessions may have saved minutes ago. Read the memory again now, and change only what this session touched.

If there is no `_ai/state.json`, save into the context files `AGENTS.md` names, with the same rules: re-read, edit only your own entries, append to history. If it names none, offer `create-brain`.

## Steps

1. Run `python _ai/tools/brain.py status`. Then go through the whole conversation, not only the last task.
2. Save each kind of thing with its command (`python _ai/tools/brain.py --help` shows the options):

| From this session | Command |
|---|---|
| Decision the person made | `decide "..." --why "..."`, plus `--closes T4` if it answers an open item |
| Item finished, with evidence | `close T4 "what happened, how we know"` |
| Anything still pending: unanswered questions, "later", promised follow-ups, chases | `add "..." --mover me`, `ai` or a name, `--due` or `--chase` |
| Something the person must choose | `add "..." --ask "...?" --option A --option B --pick 1 --why "..."` |
| Open item that moved | `set T4 ...` |
| A correction, surprise or rework | `lesson "..." --evidence "..."`, or `lesson --again L2` if it is already there |
| Exact next action | `resume "track name" "..."` |

   A resume track is one line of work. Add or update this session's track and leave the others alone. Drop a track only when its work is finished.
   Long detail goes in `_ai/topics/<name>.md`; the item's note points to it.
3. Put each document the person asked for in the output folder that `AGENTS.md` names. Working notes stay in `_ai/`. A file in a temp folder is not saved.
4. Run `python _ai/tools/brain.py check`. Fix what this session caused. Report the rest: it may be another session's. Never move a date only to silence a warning.
5. Run `status` once more and confirm that this session's entries are there and the earlier items still are.

## Report

```
**Saved**
- Next time: <the resume line>
- Decisions: <n>, Open items: <n added, n closed>, Lessons: <n>
- Documents: <path of each, or none asked for>
- Needs attention: <what check reported and why it stays, e.g. "T3: Legal was due a chase on Dec 28">

Proof: <what was re-read after saving; anything not saved>
```

If nothing new happened, change nothing and say so.
