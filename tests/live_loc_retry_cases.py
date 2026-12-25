#!/usr/bin/env python3
"""The live-loc check retries for the edge, and still fails on a real 404.

Two cases, because the retry is only correct if both hold:
  1. a URL that is 404 on the first pass and 200 on the second passes the run, and says so;
  2. a URL that stays 404 fails the run after the last attempt, with the same message.
"""
import importlib.util
import io
import os
import sys
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ll", os.path.join(ROOT, "scripts", "check_live_locs.py"))
ll = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ll)

SITEMAP = "<urlset><url><loc>https://x.test/a</loc></url><url><loc>https://x.test/b</loc></url></urlset>"


def run(sequence):
    state = {"n": 0}

    def fake_fetch(url, method="GET", timeout=30):
        if url.endswith("sitemap.xml"):
            return 200, SITEMAP
        if url.endswith("/b"):
            return sequence[min(state["n"], len(sequence) - 1)], ""
        return 200, ""

    ll.fetch = fake_fetch
    ll.RETRY_SECONDS = 0
    ll.time.sleep = lambda s: state.__setitem__("n", state["n"] + 1)
    argv = sys.argv
    sys.argv = ["check_live_locs.py", "--site", "https://x.test"]
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            rc = ll.main()
    finally:
        sys.argv = argv
    return rc, buf.getvalue()


ok = True
rc, out = run([404, 200])
if rc != 0 or "settled on attempt 2" not in out:
    print("FAIL case 1: a URL that settles on the second pass should pass and say so"); print(out); ok = False
else:
    print("case 1 ok: 404 then 200 -> pass, 'settled on attempt 2'")

rc, out = run([404, 404, 404])
if rc != 1 or "FAIL: https://x.test/b answers 404" not in out:
    print("FAIL case 2: a URL that stays 404 must fail the run with the same message"); print(out); ok = False
else:
    print("case 2 ok: 404 three times -> exit 1, 'answers 404'")

sys.exit(0 if ok else 1)
