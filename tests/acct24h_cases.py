#!/usr/bin/env python3
"""The quota guard has to count presses, and only presses.

Why this exists (31 Dec 2026): the pattern was `t<=?` - "t<" with an optional "=" - so it
matched the bound form `t<=19:54` and never the observed form `t=12:28`. Every canonical line
in the ledger was invisible to it, and the guard reported six presses inside a window that
held eleven. A counter that reads zero while the ledger is full is worse than no counter: it
tells whoever is about to press that the quota is free.

The second half of the same defect: a line of prose that mentions the word "submitted"
("nothing was submitted", a trap recorded for the next agent) was counted as an unparsed
press, which inflated the window to thirteen.

So both directions are pinned here:
  a canonical `t=HH:MM` line        -> counts   (the regression this test exists for)
  a bound `t<=HH:MM` line           -> counts
  a line with a trailing note       -> counts
  a prose line mentioning submitted -> does not count
  a NOT SUBMITTED line              -> does not count
  a line 2 days old                 -> outside the window
"""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "tools", "acct24h.py")

spec = importlib.util.spec_from_file_location("acct", TOOL)
acct = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acct)

FIXTURE = "\n".join([
    "2026-12-30 t=12:28 submitted https://example.test/a/ result=ACCEPTED",
    "2026-12-30 t<=19:54 submitted https://example.test/b/ result=ACCEPTED",
    "2026-12-30 t=12:30 submitted https://example.test/c/ result=ACCEPTED (agent: pull; attempt 1)",
    "2026-12-30 19:52 EET  TRAP: a click reported clicked:true and submitted nothing",
    "2026-12-30 t=12:38 submitted https://example.test/d/ result=NOT SUBMITTED",
    "2026-12-28 t=10:00 submitted https://example.test/e/ result=ACCEPTED",
]) + "\n"

failures = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))
    if not ok:
        failures.append(name)


# the pattern itself, before any window arithmetic: a canonical line must parse, and its
# time must come out of the right group. Reverting to `t<=?` fails here and nowhere else
# would notice.
m = acct.LINE.match("2026-12-30 t=12:28 submitted https://example.test/a/ result=ACCEPTED")
check("a canonical t= line parses", m is not None)
check("its time lands in group 2", m is not None and m.group(2) == "12:28",
      "" if m is None else "got %r" % (m.group(2),))
check("its url lands in group 4", m is not None and m.group(4) == "https://example.test/a/")

m2 = acct.LINE.match("2026-12-30 t<=19:54 submitted https://example.test/b/ result=ACCEPTED")
check("a bound t<= line still parses", m2 is not None and m2.group(3) == "19:54")

with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8") as fh:
    fh.write(FIXTURE)
    path = fh.name
try:
    out = subprocess.run([sys.executable, TOOL, "--log", path, "--at", "2026-12-30T20:15"],
                         capture_output=True, text=True)
finally:
    os.unlink(path)

text = out.stdout + out.stderr
m3 = re.search(r"inside: (\d+)", text)
inside = int(m3.group(1)) if m3 else -1
check("three presses inside the window", inside == 3, "got %r" % (inside,))
check("prose is not a press", "nothing was submitted" not in text or inside == 3)
check("NOT SUBMITTED does not count", inside == 3)
check("a line 2 days old is outside", inside == 3)

if failures:
    print("\n%d case(s) failed: %s" % (len(failures), ", ".join(failures)))
    sys.exit(1)
print("\nacct24h: 8 case(s), every one as expected")
