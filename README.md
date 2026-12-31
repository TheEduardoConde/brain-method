# Brain Method

A plugin that gives your AI a memory, a rhythm and a decision board. Built for Codex; works in any folder, at work or at home.

An AI model is already good at reading, writing and analysis. What it lacks is you: what you decided last week, who you are waiting for, what went wrong last time, and how you like to work. Brain Method keeps that in plain files that every session reads.

## Install

```sh
codex plugin marketplace add TheEduardoConde/brain-method
codex plugin add brain-method@brain-method
```

Start a new Codex session. The memory tool needs Python 3.10 or later and no packages.

If you already have other skills named `startup` or `closeout`, turn one set off, or the AI may pick the wrong one.

## First five minutes

1. Open Codex in a folder you own and say: **"Create a brain for my vendor contracts. The source files are in ../Contracts."**
2. Open `board.html` in a browser. Pick your answers, copy the line it writes, paste it to the AI.
3. When you stop, say **"closeout"**. Next time, say **"startup"**.

## What a brain looks like

```
Vendor contracts/
  AGENTS.md        the rules, read at every session
  board.html       for you: what to decide, do and wait for
  Deliverables/    finished documents for people
  _ai/             the AI's memory: open items, decisions, plans, lessons
```

Three things never mix: the AI's notes, documents for people, and source files. Sources stay where they are and are only read.

## The skills

| Say | Skill | What happens |
|---|---|---|
| "Create a brain for..." | `create-brain` | A folder with rules, memory and a board, filled from your sources |
| "Startup" | `startup` | One short briefing: where you left off, what changed, what needs you |
| "Closeout" | `closeout` | Saves decisions, open items, lessons and the exact next step |
| "Plan this" | `plan-work` | A plan with checkable steps, worked back from the deadline |
| "Side quest", "brainstorm" | `brainstorm-only` | Options and an opinion; nothing is changed |
| "Focus on X" | `focus-on-one-topic` | Everything else goes quiet until you say "end focus" |
| "What did we learn?" | `learn-from-session` | Turns a mistake into a small fix that lasts |
| "What do I need to decide?" | `make-decision-board` | Choices with a recommendation, answered by clicking |
| "Work like my chief of staff" | `how-we-work` | The working habits, and how to make them apply everywhere |

## Why it is built this way

- **Rules every session needs are in `AGENTS.md`, not in a skill.** A skill loads only when it is used. Recent Codex versions show the model skill names without descriptions, so the names say what they do.
- **A small tool writes the memory.** It re-reads the file, changes one record and saves, so two sessions can share a brain without erasing each other.
- **Dates are stored; "overdue" is computed** when you look, so nothing goes stale.
- **Lessons are counted.** Once is a note, twice is a proposed fix, three times is a script or a skill.

## Limits

- The save lock works on one computer. If a synced folder is edited on two computers at once, `check` reports conflict copies, and someone has to merge them.
- The files are plain text with no encryption. Don't put passwords or personal data in a brain, and follow your organization's rules on what AI may see.
- The board is a snapshot. Reload it after the AI saves.

## Develop

```sh
python -m unittest discover -s tests
```

MIT license.
