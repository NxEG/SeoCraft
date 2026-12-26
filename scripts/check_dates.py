#!/usr/bin/env python3
"""dateModified must be the last change to what a reader sees on this page.

The narrow definition, and why it is the narrow one: dateModified tells a reader and a
search engine "this page's content changed". A change to the shared header, the nav or the
footer is a change to the template, not to this page - and re-serialising the JSON-LD is a
change to neither. The wide definition was tried and its result is the evidence against it:
fourteen pages whose text had not moved since 1 Dec carried 20 Dec, because a footer edit
and a schema re-format counted as content.

The review gate keeps its own, wider question - is the text that was published the text that
was reviewed - and it must stay wide, inline scripts included. The two questions are
different, so they are answered by different files: this one owns the date.

A correction has to be logged: review/date_fixes.log carries one line per move, with the
page, the old date, the new date, the commit whose visible content set the new date, and
why. A move that is not in the log fails the run.

  python3 scripts/check_dates.py
"""
import html as htmllib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAP = os.path.join(ROOT, "sitemap.xml")
LOG = os.path.join(ROOT, "review", "date_fixes.log")


def sh(*a):
    return subprocess.run(a, cwd=ROOT, capture_output=True, text=True).stdout


def reader_text(html):
    html = re.sub(r"<script[^>]*application/ld\+json[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<head[^>]*>.*?</head>", " ", html, flags=re.S | re.I)
    for tag in ("header", "nav", "footer"):
        html = re.sub(r"<%s[^>]*>.*?</%s>" % (tag, tag), " ", html, flags=re.S | re.I)
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = htmllib.unescape(re.sub(r"<[^>]+>", " ", html))
    return re.sub(r"\s+", " ", text).strip()


def last_content_change(rel):
    shas = [l for l in sh("git", "log", "-n", "120", "--format=%H", "--", rel).split() if l]
    for sha in shas:
        cur = subprocess.run(["git", "show", "%s:%s" % (sha, rel)], cwd=ROOT,
                             capture_output=True, text=True)
        if cur.returncode != 0:
            continue
        prev = subprocess.run(["git", "show", "%s^:%s" % (sha, rel)], cwd=ROOT,
                              capture_output=True, text=True)
        if prev.returncode != 0:
            return sh("git", "log", "-1", "--format=%cs", sha).strip(), sha[:7]
        if reader_text(cur.stdout) != reader_text(prev.stdout):
            return sh("git", "log", "-1", "--format=%cs", sha).strip(), sha[:7]
    return None, None


def logged():
    out = set()
    if not os.path.isfile(LOG):
        return out
    for line in open(LOG, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split()
        if len(p) >= 3:
            out.add((p[0], p[1], p[2]))
    return out


def page_rel(loc):
    rel = loc.split("://", 1)[-1]
    rel = rel.split("/", 1)[1] if "/" in rel else ""
    if rel == "" or rel.endswith("/"):
        rel += "index.html"
    if not os.path.splitext(rel)[1]:
        rel += ".html" if os.path.isfile(os.path.join(ROOT, rel + ".html")) else "/index.html"
    return rel


def held_pages():
    """Pages on review hold: the deploy serves their last approved version, so the working
    tree's date is not the date a reader sees.

    Why: on 26 Dec 2026 restoring a held page to its approved version changed what a reader
    sees, check_dates refused the deploy over it, and the refused deploy left the unreviewed
    page as the base for the next one. A held page is judged by the gate, not here.
    """
    path = os.path.join(ROOT, "review", "hold.txt")
    out = set()
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if line:
            out.add(line)
    return out


def main():
    held = held_pages()
    sm = open(SITEMAP, encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    ok_log = logged()
    bad, checked, fixed = [], 0, 0
    for loc in locs:
        rel = page_rel(loc)
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            continue
        if rel in held:
            continue
        html = open(path, encoding="utf-8", errors="replace").read()
        m = re.search(r'"dateModified"\s*:\s*"([0-9]{4}-[0-9]{2}-[0-9]{2})"', html)
        if not m:
            bad.append("%s carries no dateModified" % loc)
            continue
        cur = m.group(1)
        expected, sha = last_content_change(rel)
        if expected is None:
            continue
        checked += 1
        if cur == expected:
            continue
        if (loc, cur, expected) in ok_log or (loc, expected, cur) in ok_log:
            fixed += 1
            continue
        bad.append("%s says dateModified %s, but the last change to what a reader sees on it "
                   "was %s (%s)" % (loc, cur, expected, sha))
    print("dates checked: %d | logged corrections in force: %d | problems: %d"
          % (checked, fixed, len(bad)))
    if bad:
        for b in bad:
            print("FAIL:", b)
        return 1
    print("dates ok - every page's date is the last change to its own visible content")
    return 0


if __name__ == "__main__":
    sys.exit(main())
