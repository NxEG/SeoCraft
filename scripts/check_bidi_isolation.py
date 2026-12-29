#!/usr/bin/env python3
"""Bidi isolation belongs in visible text, and nowhere else.

An Arabic page that prints a range like 50,000–99,999 lays the two numbers out right to left
unless the range is isolated, so the reader sees 99,999–50,000 while the markup is correct.
The fix is <bdi dir="ltr"> around the range in the body text.

On 29 Dec 2026 that fix was applied with a search and replace and landed in three places it
must never land:

  - inside a JSON-LD block, where markup is a syntax error: the whole schema stopped parsing
    and the structured-data guard failed with "Expecting ',' delimiter (char 642)";
  - inside a meta description, where the tags are printed in a search result;
  - and it could just as easily have landed inside a <script> or a <style>.

So the rule this guard enforces is narrow and absolute: an isolating element may appear in the
rendered body, never inside <script>, never inside <style>, and never inside an attribute
value. The count of unisolated ranges in visible text is printed too, so a page that still has
the original problem is visible in the log rather than only in a reader's screen.

    python3 scripts/check_bidi_isolation.py [--root .] [--quiet]

Exit 1 on a violation, 0 otherwise. The unisolated count is reported, not failed on: the rule
that a range must be isolated is applied page by page as pages are touched, and a guard that
fails the whole site on day one gets removed instead of respected.
"""
import argparse
import glob
import os
import re
import sys

SCRIPT = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.S | re.I)
TAG = re.compile(r"<[A-Za-z][^>]*>")
ATTR_VALUE = re.compile(r'=\s*"([^"]*)"|=\s*\'([^\']*)\'')
ISOLATOR = re.compile(r'<(bdi|bdo)\b[^>]*>|dir\s*=\s*"ltr"', re.I)
RANGE = re.compile(r"\d[\d,]*\s*[–—-]\s*\d[\d,]*")


def scan(path):
    """(violations, unisolated visible ranges) for one page."""
    html = open(path, encoding="utf-8", errors="replace").read()
    bad = []

    for m in SCRIPT.finditer(html):
        if ISOLATOR.search(m.group(0)):
            line = html.count("\n", 0, m.start()) + 1
            tag = m.group(1).lower()
            bad.append("line %d: an isolating element inside <%s>, where it is not markup but "
                       "text or a syntax error" % (line, tag))

    for m in TAG.finditer(html):
        for value in ATTR_VALUE.findall(m.group(0)):
            v = value[0] or value[1]
            if ISOLATOR.search(v):
                line = html.count("\n", 0, m.start()) + 1
                bad.append("line %d: an isolating element inside an attribute value, which is "
                           "printed as text wherever that value is shown" % line)

    # Anything before <body> is metadata: a meta description, a title, a canonical. An
    # isolating element there is either an attribute value that broke the tag open or text a
    # search engine will print, and both are wrong. This catches the shape that a
    # well-formed-attribute check cannot see, because the tag never closed.
    body_at = html.lower().find("<body")
    head = html if body_at < 0 else html[:body_at]
    for m in ISOLATOR.finditer(head):
        line = head.count("\n", 0, m.start()) + 1
        bad.append("line %d: an isolating element in the head, where it can only be metadata "
                   "or a broken attribute" % line)

    body = SCRIPT.sub(" ", html)
    # a range that already sits inside an isolating element is the fixed case, not a finding
    body = re.sub(r"<(bdi|bdo)\b[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    body = TAG.sub(" ", body)
    body = re.sub(r"<[^>]+>", " ", body)
    unisolated = len(RANGE.findall(body))
    return bad, unisolated


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    pages = sorted(glob.glob(os.path.join(a.root, "**", "*.html"), recursive=True))
    pages = [p for p in pages if "/_build/" not in p and "/node_modules/" not in p]
    if not pages:
        print("no pages to check")
        return 2
    bad, total_un = [], 0
    for p in pages:
        v, un = scan(p)
        total_un += un
        for msg in v:
            bad.append((os.path.relpath(p, a.root), msg))
    if bad:
        print("FAIL: %d isolating element(s) in a place that is not visible text" % len(bad))
        for p, msg in bad[:20]:
            print("  %s: %s" % (p, msg))
        return 1
    if not a.quiet:
        print("bidi isolation: %d page(s), 0 inside script/style/attribute; %d range(s) in "
              "visible text are not isolated" % (len(pages), total_un))
    return 0


if __name__ == "__main__":
    sys.exit(main())
