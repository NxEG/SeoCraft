#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Does the generator still produce the pages that are committed?

Why this exists: on 28 Dec 2026 every page on seocraft.net was measured byte-identical to the
repo, while _build/ produced 38 of 114 pages differently - it dropped dateModified from nine
pages and three offers and the author link from the footer. The generator was behind the site
and nothing said so; the next full rebuild would have pushed the site backwards.

It copies the repo to a temp tree, points the build scripts at it, runs every make_*.py, and
compares each HTML file with the committed one. A build that crashes is a failure, not a
match: the first version of this check reported '0 of 114 differ' because every script died on
an import error and nothing was rebuilt.

  python3 scripts/check_build_reproduces.py
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def reasons(old, new):
    out = []
    if "dateModified" in old and "dateModified" not in new:
        out.append("dateModified removed")
    if "dateModified" not in old and "dateModified" in new:
        out.append("dateModified added")

    def links(h):
        m = re.search(r"<footer>.*?</footer>", h, re.S)
        return set(re.findall(r'href="([^"]+)"', m.group(0))) if m else set()

    gone, came = sorted(links(old) - links(new)), sorted(links(new) - links(old))
    if gone:
        out.append("footer link(s) dropped: " + ", ".join(x.rsplit("/", 1)[-1] for x in gone))
    if came:
        out.append("footer link(s) added: " + ", ".join(x.rsplit("/", 1)[-1] for x in came))
    if not out:
        out.append("text differs (%d -> %d bytes)" % (len(old), len(new)))
    return out


def main():
    tmp = tempfile.mkdtemp(prefix="sc-repro-")
    try:
        files = subprocess.check_output(["git", "-C", REPO, "ls-files"], text=True).splitlines()
        for f in files:
            dst = os.path.join(tmp, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(REPO, f), dst)
        orig = {f: open(os.path.join(REPO, f), encoding="utf-8", errors="replace").read()
                for f in files if f.endswith(".html")}
        for p in glob.glob(os.path.join(tmp, "_build", "*.py")):
            s = open(p, encoding="utf-8").read().replace("/downloads/sc_tree", tmp)
            open(p, "w", encoding="utf-8").write(s)
        crashed = []
        for p in sorted(glob.glob(os.path.join(tmp, "_build", "make_*.py"))):
            if "image" in os.path.basename(p):
                continue
            r = subprocess.run([sys.executable, p], cwd=os.path.join(tmp, "_build"),
                               capture_output=True, timeout=300)
            if r.returncode != 0:
                tail = (r.stderr.decode("utf-8", "replace").strip().splitlines() or [""])[-1][:100]
                crashed.append("%s: BUILD FAILED - %s" % (os.path.basename(p), tail))
        if crashed:
            for c in crashed:
                print(c)
            print("a crashed build is a failure, not a match")
            return 2
        bad = 0
        absent = []
        for f in sorted(orig):
            p = os.path.join(tmp, f)
            if not os.path.exists(p):
                # A page the build never wrote is not a page that differs. Reporting the two
                # as one number is how a broken build reads like a content drift.
                absent.append(f)
                continue
            new = open(p, encoding="utf-8", errors="replace").read()
            if new != orig[f]:
                bad += 1
                print("%s: %s" % (f, "; ".join(reasons(orig[f], new))))
        for f in absent:
            print("%s: NOT PRODUCED - the build wrote no such file" % f)
        if absent:
            print("build wrote %d of %d page(s); %d never produced"
                  % (len(orig) - len(absent), len(orig), len(absent)))
        print("build reproduces: %d of %d page(s) differ from the committed file" % (bad, len(orig)))
        return 1 if bad else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
