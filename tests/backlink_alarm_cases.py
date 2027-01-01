#!/usr/bin/env python3
"""A path that sent something today is not a stopped path.

Why this exists (1 Jan 2027): the backlink path sent one submission at 13:37 and the record had
no `entries` row for the day - a pending submission is not yet a published link. The alarm read
"no row dated today" as "the path is stopped" and reported a path that had worked. The question
that matters is "did anything go out today", and the record answers it in the day's own line.

Both directions are pinned here, because a rule that only ever goes quiet is as useless as one
that only ever fires:
  daylog says attempts=1                  -> a submission went out      (quiet)
  daylog says status=pending              -> a submission went out      (quiet)
  daylog says attempts=0, nothing pending -> nothing went out           (alarm)
  no line for today at all                -> nothing went out           (alarm)
"""
import importlib.util
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ac", os.path.join(ROOT, "scripts", "alarm_check.py"))
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)

TODAY = "2027-01-01"
failures = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))
    if not ok:
        failures.append(name)


def record(daylog):
    fh = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    json.dump({"entries": [], "daylog": daylog}, fh)
    fh.close()
    return fh.name


cases = [
    ("attempts=1 is a submission", [{"date": TODAY, "attempts": 1, "published": 0}], True),
    ("status=pending is a submission", [{"date": TODAY, "attempts": 0, "status": "pending"}], True),
    ("attempts=0 and no pending status is not", [{"date": TODAY, "attempts": 0, "published": 0}], False),
    ("a line for another day does not count", [{"date": "2026-12-31", "attempts": 2}], False),
    ("no daylog at all is not", [], False),
]
for name, daylog, expected in cases:
    path = record(daylog)
    try:
        got = ac.submission_today(ac.daylog_today(path, TODAY))
    finally:
        os.unlink(path)
    check(name, got is expected, "got %r" % (got,))

# the alarm text has to ask the right question, not "is there a row"
src = open(os.path.join(ROOT, "scripts", "alarm_check.py"), encoding="utf-8").read()
check("the alarm asks about a submission, not only a row",
      "no submission sent today" in src)
check("and it still fires when nothing went out", "no submission sent today and no row dated today" in src)

if failures:
    print("\n%d case(s) failed: %s" % (len(failures), ", ".join(failures)))
    sys.exit(1)
print("\nbacklink alarm: %d case(s), every one as expected" % (len(cases) + 2))
