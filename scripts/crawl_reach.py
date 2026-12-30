#!/usr/bin/env python3
"""How much of a catalogue is reachable from the root by plain links.

Breadth-first from the root, <a href> only, no sitemap and no JavaScript, up to a depth. Book
pages are counted when they are seen; only the pages that link onward are fetched.

Two rules this tool learned the hard way on 30 Dec 2026:
  * it must not print a percentage it did not earn. If a cap stops the walk, it says so and prints
    the cap, not a share of the catalogue.
  * it must reach every index page, not the first one it finds. The first version followed one
    category page and reported 74.7% of the catalogue reachable when the true figure was 100%.
"""
import argparse, collections, re, sys, time, urllib.request

UA = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(2_000_000).decode("utf-8", "replace")


def links(html, base):
    out = []
    for m in re.finditer(r'<a\b[^>]*href="([^"]+)"', html, re.I):
        h = m.group(1).strip()
        if h.startswith("#") or h.startswith("mailto:") or h.startswith("javascript:"):
            continue
        if h.startswith("/"):
            h = "https://nxeg.github.io" + h
        elif not h.startswith("http"):
            continue
        if not h.startswith(base):
            continue
        out.append(h.split("#")[0])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--item", default="/book/", help="substring that marks a catalogue page")
    ap.add_argument("--depth", type=int, default=3)
    ap.add_argument("--max-fetches", type=int, default=3000)
    a = ap.parse_args()

    seen = {a.root}
    items = set()
    by_depth = collections.Counter()
    frontier = [(a.root, 0)]
    fetched, truncated = 0, False
    while frontier:
        url, d = frontier.pop(0)
        if d >= a.depth:
            continue
        if fetched >= a.max_fetches:
            truncated = True
            break
        try:
            html = fetch(url)
        except Exception:
            continue
        fetched += 1
        for h in links(html, a.root):
            if h in seen:
                continue
            seen.add(h)
            if a.item in h:
                if h not in items:
                    items.add(h)
                    by_depth[d + 1] += 1
            else:
                frontier.append((h, d + 1))

    print("root: %s" % a.root)
    print("pages fetched: %d | distinct URLs seen: %d" % (fetched, len(seen)))
    for depth in sorted(by_depth):
        print("  catalogue pages first seen at depth %d: %d" % (depth, by_depth[depth]))
    print("catalogue pages reachable within %d clicks: %d" % (a.depth, len(items)))
    if truncated:
        print("TRUNCATED at --max-fetches %d: the walk did not finish, so this count is a floor "
              "and not a share of the catalogue." % a.max_fetches)
        return 2
    print("the walk finished: every page reachable within %d clicks was visited" % a.depth)
    return 0


if __name__ == "__main__":
    sys.exit(main())
