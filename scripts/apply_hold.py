#!/usr/bin/env python3
"""Put every held page back to the version the site is already serving.

The deploy publishes the working tree, so "do not publish this page yet" means the tree has
to carry the published version of it. For each path in review/hold.txt this restores the
file from the commit being deployed over (BASE_REF). A held page that did not exist in that
commit is removed from the tree, so a page under review cannot go live by being new.

What it does not do: delete a page from the site, turn it into a 404, or touch a page that
is not on the list. And it never silently hides a change - scripts/check_review_gate.py
prints, for every held page whose article body changed, that the new text is not published
yet, and the workflow puts that line in the run summary.

Run: python3 scripts/apply_hold.py            (BASE_REF from the environment)
     python3 scripts/apply_hold.py --base SHA
"""
import argparse
import os
import re
import subprocess
import sys


def _root():
    env = os.environ.get("REVIEW_GATE_ROOT")
    if env:
        return os.path.abspath(env)
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


ROOT = _root()
HOLD = os.path.join(ROOT, "review", "hold.txt")


def base_ref(explicit=None):
    ref = (explicit or os.environ.get("BASE_REF") or "").strip()
    if ref and not re.fullmatch(r"0+", ref):
        return ref
    for candidate in ("origin/main", "HEAD"):
        r = subprocess.run(["git", "-C", ROOT, "rev-parse", "--verify", candidate],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return candidate
    return None


def load_hold():
    if not os.path.exists(HOLD):
        return []
    out = []
    for line in open(HOLD, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if line and line not in out:
            out.append(line)
    return out


def published(rel, base):
    """The file's content at the base commit, or None when the base did not have it."""
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (base, rel)],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", help="restore from this commit instead of BASE_REF/origin/main")
    a = ap.parse_args()
    base = base_ref(a.base)
    held = load_hold()
    if not held:
        print("no page on hold: the deploy publishes the working tree as it is")
        return 0
    if not base:
        print("no base commit to restore from: refusing to publish a held page")
        return 1
    restored, removed, missing = [], [], []
    for rel in held:
        old = published(rel, base)
        path = os.path.join(ROOT, rel)
        if old is None:
            if os.path.exists(path):
                os.remove(path)
                removed.append(rel)
            else:
                missing.append(rel)
            continue
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(old)
        restored.append(rel)
    for rel in restored:
        print("held: %s keeps its published version from %s" % (rel, base))
    for rel in removed:
        print("held: %s is new in this commit and is left out of the deploy" % rel)
    for rel in missing:
        print("held: %s is listed but neither the base nor the tree has it" % rel)
    print("%d page(s) on hold: %d restored, %d left out" % (len(held), len(restored), len(removed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
