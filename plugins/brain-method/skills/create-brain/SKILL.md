---
name: create-brain
description: Use when the user wants to create a brain, set up a workspace or project memory for an area of work, or have the AI remember things between sessions, or when AI notes are mixed up with people's documents.
---

# Create a brain

A brain is one folder for one area of work. It keeps three things apart: the AI's memory (`_ai/`), documents for people, and source files, which stay where they are and are only read.

## Decide

- **One brain per area** that has its own people, sources and rhythm. Something that ends in a week is a topic in an existing brain.
- **Where:** a folder the person owns. If the current folder is a shared source or a code repository, make the brain in a new folder beside it.
- **Name, purpose, sources, output folder:** take them from what the person said and from looking around. Ask only if you can't tell what the brain is for.

## Do

1. Look for an existing brain or notes on the same area first. Extend those; don't start a second memory.
2. Run the tool from this plugin. It is `../../scripts/brain.py`, relative to this file:

```
python "<plugin>/scripts/brain.py" --root "<brain folder>" init --name "Vendor renewals" --purpose "Decide each renewal before its notice date" --source "../Contracts" --output "Deliverables"
```

   It never overwrites. An existing `AGENTS.md` keeps its text and gets the brain's rules added below it. Leave out `--output` to get a `Deliverables` folder.
3. From now on use the copy inside the brain: `python _ai/tools/brain.py`. It works without this plugin.
4. Read the sources and fill the memory, so it is useful today: open items with dates and who moves next, real decisions with options and a pick, and one `resume` line. Mark what you couldn't verify in the note.
   Give every item and decision a `--due`: the last day it can still be acted on, not the event itself. A renewal is due before its notice date. If that date is unknown, make finding it an item due this week.
5. Write the person's own rules for this area under "Rules of this brain" in `AGENTS.md`. Keep that file under 150 lines; detail goes in `_ai/topics/`.
6. Run `check`, then confirm that the source files are unchanged.

If Python isn't available, create the same folders, `AGENTS.md` from `../../scripts/AGENTS.template.md`, and `_ai/state.json` by hand as `{"schema":1,"name":"","purpose":"","next_item":1,"next_lesson":1,"resume":[],"items":[],"lessons":[]}`. Say that the board can't be built yet.

## Report

Lead with the first decision or deadline you found. Then: the folder, that `board.html` opens in a browser, and the two words to remember, **startup** and **closeout**. End with a `Proof:` line.

## Add skills later

When the same instructions have been needed three times, turn them into a skill in the brain's `.agents/skills/<name>/SKILL.md`. Name it after the task, because the AI may see only the name.
