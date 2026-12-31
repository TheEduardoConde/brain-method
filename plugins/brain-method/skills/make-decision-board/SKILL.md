---
name: make-decision-board
description: Use when the user asks for a board, a dashboard, what needs a decision, or an easier way to see and choose, or when more than a few choices are waiting.
---

# Make a decision board

A board exists so the person can decide fast. Show what they must choose, with a recommendation, before anything else.

## The brain's own board

`board.html` is rebuilt at every save. It works offline, computes late dates when it is opened, and turns clicked choices into one line to paste back ("T4: option 2").

1. Turn each real choice into an item: `add "Printer lease renewal" --due 2027-01-10 --ask "Renew, renegotiate or leave?" --option "Renew" --option "Renegotiate" --option "Leave" --pick 2 --why "14 open tickets give us leverage"`.
   - The question can be answered by picking. Options are real, and differ in what happens next.
   - `--pick` is what you would do. `--why` is the one fact that decides it. Put costs, limits and the source in `--note`.
2. Run `python _ai/tools/brain.py build` and give the person the path to `board.html`.
3. When they paste an answer, run `decide "..." --why "..." --closes T4` for each. Then `add` the next step it creates, with a date, and update the `resume` line: a decision with no next step isn't finished. Carry out what needs no further approval.

## A board about data

For numbers rather than choices, build one self-contained HTML file in the output folder:

- **Top:** the answer in a sentence, and the decision it supports.
- **Next:** three to five figures, each compared with a target or an earlier period.
- **Then:** the one or two charts or the table that explain them. Label directly, start bars at zero, and don't rely on color alone.
- **Bottom:** source, date of the data, and what is missing.

Calculate every figure from the source with a script and check the totals against it. Put text into the page as text, never as HTML. Open the page and look at it before you hand it over. If the organization has a reporting tool or a brand style, use that.
