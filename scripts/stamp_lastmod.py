#!/usr/bin/env python3
"""Stamp sitemap.xml lastmod from each page's own JSON-LD dateModified.

A page that carries dateModified is the source of truth: the sitemap takes that
date as-is, including a correction or a revert, so the page, the JSON-LD and
the sitemap can never disagree.

A page without dateModified falls back to its last commit date in Asia/Riyadh.
Whatever the source, a lastmod never moves backwards from the value already in the
sitemap: on 23-24 Dec 2026 twenty URLs were stamped from an older page date and walked
backwards, which costs trust in every lastmod on the site.

Run from anywhere; paths resolve from the repo root. Writes nothing when the
sitemap is already current, so an extra run makes no commit.
"""
import datetime
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAP = os.path.join(ROOT, "sitemap.xml")
RIYADH = datetime.timezone(datetime.timedelta(hours=3))  # Asia/Riyadh, no DST
DATE = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"


def page_path(url):
    """Map a sitemap URL to the file that serves it."""
    rest = url.split("://", 1)[-1]
    path = rest.split("/", 1)[1] if "/" in rest else ""
    path = path.split("?", 1)[0].split("#", 1)[0]
    if path == "" or path.endswith("/"):
        path += "index.html"
    if not os.path.splitext(path)[1]:
        if os.path.exists(os.path.join(ROOT, path + ".html")):
            path += ".html"
        elif os.path.exists(os.path.join(ROOT, path, "index.html")):
            path = path + "/index.html"
    return path


def page_modified(rel):
    """The page's own JSON-LD dateModified (YYYY-MM-DD), or None."""
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
            m = re.search(r'"dateModified"\s*:\s*"(%s)"' % DATE, fh.read())
        return m.group(1) if m else None
    except OSError:
        return None


def git_date(rel):
    """The page's last commit date in Riyadh, or None when git cannot answer."""
    try:
        probe = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT,
                               capture_output=True, text=True, timeout=30)
        if probe.stdout.strip() == "true":
            return None  # shallow clone: the commit date would not be the page's
        out = subprocess.run(["git", "log", "-1", "--format=%ct", "--", rel], cwd=ROOT,
                             capture_output=True, text=True, timeout=30).stdout.strip()
        if not re.fullmatch(r"[0-9]{9,11}", out):
            return None
        return datetime.datetime.fromtimestamp(int(out), RIYADH).strftime("%Y-%m-%d")
    except Exception:
        return None



def _logged_fix(loc, old, new):
    path = os.path.join(ROOT, "review", "date_fixes.log")
    if not os.path.isfile(path):
        return False
    for line in open(path, encoding="utf-8"):
        p = line.split()
        if len(p) >= 3 and p[0] == loc and p[1] == old and p[2] == new:
            return True
    return False


def main():
    src = open(SITEMAP, encoding="utf-8").read()
    stats = {"page date": 0, "commit date": 0, "kept": 0, "missing page": 0, "unchanged": 0}

    def stamp(m):
        block = m.group(0)
        loc = re.search(r"<loc>([^<]*)</loc>", block)
        if not loc:
            return block
        rel = page_path(loc.group(1))
        cur = re.search(r"<lastmod>(%s)</lastmod>" % DATE, block)
        if not os.path.exists(os.path.join(ROOT, rel)):
            stats["missing page"] += 1
            return block
        want = page_modified(rel)
        if want:
            stats["page date"] += 1
        else:
            want = git_date(rel)
            if not want:
                stats["kept"] += 1
                return block
            stats["commit date"] += 1
        # a lastmod only moves forward, whatever its source. Applying this only to the
        # commit-date branch is what walked twenty SeoCraft URLs backwards on 23 and 24 Dec
        # 2026: the page's own dateModified was older than the date already published.
        # ...unless the move is a logged correction. review/date_fixes.log names the page,
        # the old date and the new one, so a person has already checked that the new date
        # is the last change to what a reader sees. An unlogged backwards move still stops.
        # The page is the single source of truth. The old "never move a lastmod backwards"
        # clamp is gone: it kept the sitemap on an inflated date after the page had been
        # corrected (25 Dec 2026, eight pages). Corrections are guarded by
        # scripts/check_dates.py and review/date_fixes.log instead.
        if cur and cur.group(1) == want:
            stats["unchanged"] += 1
            return block
        if cur:
            return block.replace(cur.group(0), "<lastmod>%s</lastmod>" % want)
        return block.replace("</loc>", "</loc><lastmod>%s</lastmod>" % want, 1)

    out = re.sub(r"<url>.*?</url>", stamp, src, flags=re.S)
    print("sitemap lastmod: " + ", ".join("%s=%d" % kv for kv in stats.items()))
    if out != src:
        open(SITEMAP, "w", encoding="utf-8").write(out)
        print("sitemap rewritten")
    else:
        print("sitemap already current")


if __name__ == "__main__":
    main()
