#!/usr/bin/env python3
"""The deploy alarm has to fire on a broken repo and stay quiet on a healthy one.

Why this exists (25 Dec 2026): the alarm reported a site as stale for 542 hours while that
site was publishing every day - it was watching the wrong repository. An alarm nobody
trusts is worse than no alarm, so the three branches are pinned here against a fake API:
  1. no successful run at all            -> ALARM, exit 1
  2. pushed an hour ago, last green 30h  -> ALARM (stuck), exit 1
  3. nothing pushed for 40 hours either  -> quiet, exit 0
"""
import importlib.util
import io
import os
import sys
from contextlib import redirect_stdout

# the fake API replaces the network, so any non-empty token will do; without one main()
# stops before it ever asks a question and every case would fail for the wrong reason
os.environ.setdefault("GITHUB_TOKEN", "test-token")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ac", os.path.join(ROOT, "scripts", "alarm_check.py"))
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)

def stamp(hours_ago):
    # The script measures ages against the real clock, so the fixture has to be built
    # from the real clock too. A fixed base date made this test pass only on the day it
    # was written: two days later "pushed 1 hour ago" had aged past the 26-hour quiet
    # window and case 2 flipped to quiet, failing the gate and blocking every deploy.
    import datetime
    t = datetime.datetime.now(datetime.timezone.utc)
    return (t - datetime.timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(success_hours_ago, pushed_hours_ago):
    def fake_api(url, token=None):
        if url.endswith("/actions/runs?per_page=25"):
            runs = []
            if success_hours_ago is not None:
                runs.append({"created_at": stamp(success_hours_ago), "conclusion": "success",
                             "name": "deploy pages", "head_sha": "abc1234"})
            return {"workflow_runs": runs}
        if "/repos/" in url and url.count("/") == 5:
            return {"pushed_at": stamp(pushed_hours_ago)}
        return []
    ac.api = fake_api
    argv = sys.argv
    sys.argv = ["alarm_check.py", "--watch", "NxEG/fake"]
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            rc = ac.main()
    finally:
        sys.argv = argv
    return rc, buf.getvalue()


ok = True
rc, out = run(None, 1)
if rc != 1 or "no successful workflow run at all" not in out:
    print("FAIL case 1: a repo that never went green must raise an alarm"); print(out); ok = False
else:
    print("case 1 ok: never green -> ALARM, exit 1")

rc, out = run(30, 1)
if rc != 1 or "ALARM" not in out or "and a push" not in out:
    print("FAIL case 2: a push with no green run after it is stuck, not quiet"); print(out); ok = False
else:
    print("case 2 ok: pushed 1h ago, last green 30h ago -> ALARM (stuck), exit 1")

rc, out = run(40, 40)
if rc != 0 or "quiet" not in out or "ALARM" in out:
    print("FAIL case 3: nothing pushed is quiet, not an alarm"); print(out); ok = False
else:
    print("case 3 ok: nothing pushed for 40h -> quiet, exit 0")

sys.exit(0 if ok else 1)
