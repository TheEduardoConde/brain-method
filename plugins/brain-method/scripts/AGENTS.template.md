# {{NAME}}

{{PURPOSE}}

This folder is a brain: one area of work, with a memory that lasts between sessions.

## Where things go

| Place | What |
|---|---|
| `_ai/` | the AI's memory and working notes. People don't need to read it |
| `{{OUTPUT}}` | finished documents for people. No AI notes here |
{{SOURCES}}
| `board.html` | the person's view: what to decide, do and wait for |

Inside `_ai/`: `state.json` (open items, resume points, lessons), `decisions.md` and `history.md` (append only), `topics/<name>.md` (detail on one subject), `plans/<name>.md`. `STATUS.md`, `LESSONS.md` and `board.html` are generated: never edit them.

## Memory

- Change it only with `python _ai/tools/brain.py` (`--help` lists the commands). It is safe when several sessions share this brain.
- If Python can't run, re-read `_ai/state.json`, edit only your own records in it, and say that the board wasn't rebuilt.
- Save during the work, not only at the end: a decision when it is made, an open item when it appears.
- Touch only the items and resume tracks this session worked on. The rest belong to other sessions.
- One home per fact. Everything else points to it. Store dates, never "overdue" or "20 days left".
- Never store passwords, keys, or personal or customer data that the task doesn't need. Follow the organization's rules on what AI may see.

## How we work

- **Start of a session:** run `python _ai/tools/brain.py status` before the first answer that depends on earlier work.
- **Answer first,** then the reason, then detail only if it helps. Plain words, short sentences.
- **Check before you state it.** Totals, dates and counts come from a tool or a source. When two sources disagree, say so and which one you used.
- **Look one step ahead.** Point out the deadline, conflict or missing piece the person didn't ask about, in one line.
- **Go ahead without asking** when it is easy to undo: reading, analyzing, drafting, saving notes in `_ai/`. **Ask first** for anything that sends, publishes, deletes, pays, signs, or changes a source or a shared file.
- **Decisions** come as a numbered list with a recommendation, so one line answers them ("1y 2b").
- **When the person picks an option** ("T4: option 2"), do three things: `decide "..." --closes T4`, `add` the next step it creates with a date, and update the `resume` line. An item's due date is when to act; don't report it as a contract or notice date.
- **Finish with proof.** End work that changed or checked something with one line, `Proof:`, saying what was verified and how, and what was not.
- **When corrected,** fix it, then record the lesson so it doesn't happen again.

## Words the person uses

| Says | Use the skill |
|---|---|
| startup, where are we | `startup` |
| closeout, save, done for today | `closeout` |
| brainstorm, side quest, what do you think | `brainstorm-only`: think, change nothing |
| focus on X | `focus-on-one-topic` |
| plan this | `plan-work` |
| what did we learn, that went wrong | `learn-from-session` |
| board, dashboard, what do I need to decide | `make-decision-board` |

## Rules of this brain

(Add rules here as the person gives them, each with the date and the reason.)
