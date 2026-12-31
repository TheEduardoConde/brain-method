#!/usr/bin/env python3
"""brain.py: the memory of a brain (a folder where a person and an AI work on one area). Python 3.10+, no packages.

Every change re-reads the file on disk, touches one record and saves at once, so several sessions can share a brain.
Run it from the brain's folder, or pass --root.

  init --name "Vendor renewals" --purpose "..." [--source PATH ...] [--output PATH]
  status                                     what is open, by who moves next (dates compared with today)
  add "Title" [--mover me|ai|NAME] [--due D] [--chase D] [--critical] [--topic T] [--note N]
              [--ask "Question?" --option "A" --option "B" --pick 1 --why "..."]
  set ID [same options] [--title T]          change only what you name; "" clears a field
  close ID "what happened, and the evidence"
  resume TRACK "exact next action"           one line per track; --drop removes a track that is finished
  decide "Decision" [--why "..."] [--closes ID]
  lesson "What we learned" [--evidence E] [--fix F]      lesson --again L2 --evidence E  counts it again
  check                                      problems to fix before closing out
  build                                      rewrite STATUS.md, LESSONS.md and board.html from the data

Dates are YYYY-MM-DD. mover: me = the person, ai = the assistant, anything else = who we are waiting for.
"""
import argparse
import contextlib
import datetime as dt
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
AI = "_ai"
MARK = ("<!-- brain-method:start -->", "<!-- brain-method:end -->")
LOCK_STALE_S = 60


def today():
    return os.environ.get("BRAIN_TODAY") or dt.date.today().isoformat()


def fail(text):
    sys.exit(f"STOPPED: {text}")


def date(value):
    if value == "":
        return ""
    try:
        return dt.date.fromisoformat(value).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a YYYY-MM-DD date")


def one_line(text):
    return " ".join(str(text).split())


def read(path):
    for attempt in range(20):
        try:
            return path.read_text(encoding="utf-8-sig")
        except PermissionError:  # Windows refuses for a moment while another session swaps the file
            if attempt == 19:
                raise
            time.sleep(0.1)


def write(path, text):
    """Write beside the file, then swap, so a crash or a sync never leaves half a file."""
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    for attempt in range(20):
        try:
            os.replace(temp, path)
            return
        except PermissionError:  # a sync client or viewer holds the file for a moment
            if attempt == 19:
                temp.unlink(missing_ok=True)
                raise
            time.sleep(0.1)


@contextlib.contextmanager
def turn(root):
    lock = root / AI / ".lock"
    for _ in range(100):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except (FileExistsError, PermissionError):
            with contextlib.suppress(OSError):
                if time.time() - lock.stat().st_mtime > LOCK_STALE_S:
                    lock.unlink()
                    continue
            time.sleep(0.1)
    else:
        fail("another session is saving. Wait a few seconds and run the same command again.")
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            lock.unlink()


def load(root):
    path = root / AI / "state.json"
    if not path.exists():
        fail(f"no brain here ({path} does not exist). Use --root, or init to create one.")
    try:
        return json.loads(read(path))
    except ValueError as error:
        fail(f"{path} is not valid JSON ({error}). Repair it; do not replace it.")


def append(path, heading, line):
    if not path.exists():
        path.write_text(f"# {heading}\n\n", encoding="utf-8", newline="\n")
    old = path.read_bytes()
    with open(path, "ab") as handle:
        handle.write((b"" if not old or old.endswith(b"\n") else b"\n") + line.encode("utf-8") + b"\n")


def find(state, item_id):
    for item in state["items"]:
        if item["id"].lower() == item_id.lower():
            return item
    fail(f"no open item {item_id}. Open: {', '.join(i['id'] for i in state['items']) or 'none'}")


def order(item):
    return (not item.get("critical"), item.get("due") or item.get("chase") or "9999", int(item["id"][1:]))


def groups(state):
    items = sorted(state["items"], key=order)
    return [
        ("Decide", [i for i in items if i.get("ask")]),
        ("You do", [i for i in items if not i.get("ask") and i["mover"] == "me"]),
        ("AI can do", [i for i in items if not i.get("ask") and i["mover"] == "ai"]),
        ("Waiting on others", [i for i in items if not i.get("ask") and i["mover"] not in ("me", "ai")]),
    ]


def describe(item, now=None):
    """now=None writes dates only: a saved file must never say 'overdue', because it goes stale."""
    out = f"{item['id']} {item['title']}"
    if item.get("critical"):
        out += " [critical]"
    if item["mover"] not in ("me", "ai"):
        out += f" | waiting on {item['mover']}"
    for key, late in (("due", "OVERDUE"), ("chase", "CHASE NOW")):
        if item.get(key):
            out += f" | {key} {item[key]}"
            if now and (item[key] < now or (key == "chase" and item[key] == now)):
                out += f" ({late})"
            elif now and item[key] == now:
                out += " (today)"
    if item.get("topic"):
        out += f" | {item['topic']}"
    if item.get("ask"):
        ask = item["ask"]
        out += f"\n    {ask['question']}"
        for n, option in enumerate(ask["options"], 1):
            out += f"\n    {n}. {option}" + (" (recommended" + (f": {ask['why']}" if ask.get("why") else "") + ")"
                                             if n == ask.get("pick") else "")
    if item.get("note"):
        out += f"\n    {item['note']}"
    return out


def report(state, now=None):
    out = [f"# {state['name']}", ""]
    if state.get("purpose"):
        out += [state["purpose"], ""]
    out += ["## Pick up here"]
    out += [f"- **{r['track']}** ({r['updated']}): {r['text']}" for r in state["resume"]] or ["- Nothing in progress."]
    for title, items in groups(state):
        if items:
            out += ["", f"## {title} ({len(items)})"] + [f"- {describe(i, now)}" for i in items]
    repeated = [l for l in state["lessons"] if l["seen"] > 1]
    if repeated:
        out += ["", "## Lessons seen more than once"]
        out += [f"- {l['id']} (seen {l['seen']}): {l['text']}" + (f" Fix: {l['fix']}" if l.get("fix") else "")
                for l in repeated]
    return "\n".join(out) + "\n"


def recent_decisions(root, count=8):
    path = root / AI / "decisions.md"
    lines = path.read_text(encoding="utf-8-sig").splitlines() if path.exists() else []
    return [l[2:] for l in lines if l.startswith("- ")][-count:][::-1]


def build(root, state):
    generated = "<!-- Generated by brain.py. Do not edit; change the data with brain.py. -->\n"
    write(root / AI / "STATUS.md", generated + report(state))
    rows = [f"- {l['id']} (seen {l['seen']}, last {l['updated']}): {l['text']}"
            + (f"\n  - Fix: {l['fix']}" if l.get("fix") else "")
            + "".join(f"\n  - {e}" for e in l["evidence"]) for l in state["lessons"]]
    write(root / AI / "LESSONS.md", generated + "# Lessons\n\n" + ("\n".join(rows) or "None yet.") + "\n")
    data = json.dumps({**state, "decisions": recent_decisions(root)}, ensure_ascii=False).replace("<", "\\u003c")
    write(root / "board.html", (HERE / "board.template.html").read_text(encoding="utf-8").replace("__BRAIN_DATA__", data))


def save(root, state):
    state["updated"] = dt.datetime.now().astimezone().isoformat(timespec="minutes")
    write(root / AI / "state.json", json.dumps(state, indent=1, ensure_ascii=False) + "\n")
    build(root, state)


def apply(item, args):
    for key in ("mover", "due", "chase", "topic", "note", "title"):
        value = getattr(args, key, None)
        if value is not None:
            item[key] = one_line(value)
    if not item.get("mover") or not item.get("title"):
        fail("an item needs a title and a mover (me, ai or a name).")
    if item["mover"].lower() in ("me", "ai"):
        item["mover"] = item["mover"].lower()
    if args.critical is not None:
        item["critical"] = args.critical
    if args.ask == "":
        item.pop("ask", None)
    elif args.ask or args.option or args.pick or args.why is not None:
        ask = item.get("ask") or {"question": "", "options": []}
        ask["question"] = one_line(args.ask or ask["question"])
        ask["options"] = [one_line(o) for o in args.option] if args.option else ask["options"]
        ask["pick"] = args.pick or ask.get("pick")
        ask["why"] = one_line(args.why) if args.why is not None else ask.get("why", "")
        if not ask["question"] or len(ask["options"]) < 2:
            fail("a decision needs --ask and at least two --option.")
        if ask["pick"] and not 1 <= ask["pick"] <= len(ask["options"]):
            fail(f"--pick must be 1 to {len(ask['options'])}.")
        item["ask"] = ask
    item["updated"] = today()


def cmd_init(root, args):
    ai = root / AI
    for folder in (ai / "topics", ai / "plans", ai / "tools"):
        folder.mkdir(parents=True, exist_ok=True)
    for name in ("brain.py", "board.template.html"):
        if HERE / name != ai / "tools" / name:
            shutil.copyfile(HERE / name, ai / "tools" / name)
    new = not (ai / "state.json").exists()
    if not new:
        with turn(root):
            build(root, load(root))
        print(f"Already a brain: kept its memory and AGENTS.md, refreshed the tool in {ai / 'tools'}.")
        return
    if not args.name:
        fail("init needs --name for a new brain.")
    output = args.output or "Deliverables"
    template = (HERE / "AGENTS.template.md").read_text(encoding="utf-8")
    sources = "\n".join(f"| `{s}` | source files; read only, never write or save notes here |" for s in args.source) \
        or "| (none named yet) | source files are read only, wherever they are |"
    for key, value in (("NAME", one_line(args.name)), ("PURPOSE", one_line(args.purpose or "")),
                       ("SOURCES", sources), ("OUTPUT", output)):
        template = template.replace("{{" + key + "}}", value)
    block = f"{MARK[0]}\n{template.strip()}\n{MARK[1]}\n"
    agents = root / "AGENTS.md"
    old = agents.read_text(encoding="utf-8-sig") if agents.exists() else ""
    if MARK[0] not in old:
        write(agents, (old.rstrip() + "\n\n" if old.strip() else "") + block)
    if not args.output:
        (root / output).mkdir(exist_ok=True)
    if not (ai / "decisions.md").exists():
        (ai / "decisions.md").write_text("# Decisions\n\nAppend only: date, decision, why.\n\n", encoding="utf-8",
                                         newline="\n")
    with turn(root):
        save(root, {"schema": 1, "name": one_line(args.name), "purpose": one_line(args.purpose or ""), "next_item": 1,
                    "next_lesson": 1, "resume": [], "items": [], "lessons": []})
    print(f"Created the brain '{args.name}' in {root}\n  AGENTS.md   rules, read at every session\n"
          f"  {AI}/        the AI's memory\n  board.html  for the person: open in a browser\n  {output}: finished documents")


def cmd_add(root, args):
    state = load(root)
    item = {"id": f"T{state['next_item']}", "title": args.text, "mover": "me", "created": today()}
    apply(item, args)
    state["next_item"] += 1
    state["items"].append(item)
    save(root, state)
    print("Added " + describe(item, today()))


def cmd_set(root, args):
    state = load(root)
    item = find(state, args.id)
    apply(item, args)
    save(root, state)
    print("Changed " + describe(item, today()))


def retire(root, state, item, result):
    append(root / AI / "history.md", "Finished items", f"- {today()} {item['id']} {item['title']}: {one_line(result)}")
    state["items"].remove(item)


def cmd_close(root, args):
    if not args.result.strip():
        fail("say what happened and the evidence.")
    state = load(root)
    item = find(state, args.id)
    retire(root, state, item, args.result)
    save(root, state)
    print(f"Closed {item['id']} {item['title']}")


def cmd_resume(root, args):
    state = load(root)
    track = one_line(args.track)
    rest = [r for r in state["resume"] if r["track"].lower() != track.lower()]
    if args.drop:
        if len(rest) == len(state["resume"]):
            fail(f"no track '{track}'.")
    elif not args.text:
        fail("give the exact next action, or --drop.")
    else:
        rest.insert(0, {"track": track, "text": one_line(args.text), "updated": today()})
    state["resume"] = rest
    save(root, state)
    print("Pick up here:\n" + ("\n".join(f"  {r['track']}: {r['text']}" for r in rest) or "  nothing"))


def cmd_decide(root, args):
    state = load(root)
    item = find(state, args.closes) if args.closes else None
    text = one_line(args.text)
    append(root / AI / "decisions.md", "Decisions", f"- {today()}: {text.rstrip('.')}." + (f" Why: {one_line(args.why)}" if args.why else "")
           + (f" ({item['id']})" if item else ""))
    if item:
        retire(root, state, item, f"decided: {text}")
    save(root, state)
    print(f"Recorded: {text}" + (f" Closed {item['id']}." if item else ""))


def cmd_lesson(root, args):
    state = load(root)
    if args.again:
        found = [l for l in state["lessons"] if l["id"].lower() == args.again.lower()]
        if not found:
            fail(f"no lesson {args.again}.")
        lesson = found[0]
        lesson["seen"] += 1
    elif args.text:
        lesson = {"id": f"L{state['next_lesson']}", "text": one_line(args.text), "seen": 1, "evidence": [], "fix": ""}
        state["next_lesson"] += 1
        state["lessons"].append(lesson)
    else:
        fail("give the lesson, or --again ID.")
    if args.evidence:
        lesson["evidence"].append(f"{today()}: {one_line(args.evidence)}")
    if args.fix:
        lesson["fix"] = one_line(args.fix)
    lesson["updated"] = today()
    save(root, state)
    print(f"{lesson['id']} (seen {lesson['seen']}): {lesson['text']}")
    if lesson["seen"] > 1 and not lesson["fix"]:
        print("Seen more than once and no fix yet: propose one.")


def cmd_check(root, args):
    state, now, bad = load(root), today(), []
    known = {"state.json", "STATUS.md", "LESSONS.md", "decisions.md", "history.md"}
    stems = {Path(k).stem.lower() for k in known}
    for path in (root / AI).iterdir():
        if path.is_file() and path.name not in known and not path.name.startswith("."):
            if any(re.match(rf"{re.escape(s)}[-_ (]", path.name.lower()) for s in stems):
                bad.append(f"sync conflict copy: {path.name}. Merge what only it holds, then move it out of the brain.")
    for path in root.glob("*"):
        if re.match(r"(agents[-_ (].*\.md|board[-_ (].*\.html)$", path.name.lower()):
            bad.append(f"sync conflict copy: {path.name}")
    if state["items"] and not state["resume"]:
        bad.append("open items but nothing under 'Pick up here': run resume with the exact next action.")
    for item in state["items"]:
        if item.get("due") and item["due"] < now:
            bad.append(f"{item['id']} was due {item['due']}: finish it, or move the date and say why in --note.")
        if item.get("chase") and item["chase"] <= now:
            bad.append(f"{item['id']} chase date {item['chase']} reached: has {item['mover']} answered? Check the source.")
        if item["mover"] not in ("me", "ai") and not item.get("chase"):
            bad.append(f"{item['id']} waits on {item['mover']} with no chase date.")
    print("\n".join(f"LOOK  {b}" for b in bad) if bad else "OK    nothing to fix")
    return 2 if bad else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=".")
    sub = parser.add_subparsers(dest="command", required=True)
    fields = argparse.ArgumentParser(add_help=False)
    for name in ("mover", "topic", "note", "ask", "why"):
        fields.add_argument(f"--{name}")
    fields.add_argument("--due", type=date)
    fields.add_argument("--chase", type=date)
    fields.add_argument("--option", action="append")
    fields.add_argument("--pick", type=int)
    fields.add_argument("--critical", action=argparse.BooleanOptionalAction)

    p = sub.add_parser("init")
    p.add_argument("--name")
    p.add_argument("--purpose")
    p.add_argument("--source", action="append", default=[])
    p.add_argument("--output")
    sub.add_parser("add", parents=[fields]).add_argument("text")
    p = sub.add_parser("set", parents=[fields])
    p.add_argument("id")
    p.add_argument("--title")
    p = sub.add_parser("close")
    p.add_argument("id")
    p.add_argument("result")
    p = sub.add_parser("resume")
    p.add_argument("track")
    p.add_argument("text", nargs="?")
    p.add_argument("--drop", action="store_true")
    p = sub.add_parser("decide")
    p.add_argument("text")
    p.add_argument("--why")
    p.add_argument("--closes")
    p = sub.add_parser("lesson")
    p.add_argument("text", nargs="?")
    for name in ("again", "evidence", "fix"):
        p.add_argument(f"--{name}")
    for name in ("status", "check", "build"):
        sub.add_parser(name)
    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.command == "init":
        return cmd_init(root, args)
    if args.command == "status":
        return print(f"Today: {today()}\n" + report(load(root), today()), end="")
    if args.command == "check":
        return cmd_check(root, args)
    load(root)  # a clear message before taking the turn
    with turn(root):
        if args.command == "build":
            build(root, load(root))
            print(f"Built {root / 'board.html'}")
            return 0
        return globals()[f"cmd_{args.command}"](root, args)


if __name__ == "__main__":
    sys.exit(main())
