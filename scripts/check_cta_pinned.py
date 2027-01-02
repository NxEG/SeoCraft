#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every article's closing call to action must be the one pinned to its slug.

The CTA used to be chosen by the article's alphabetical position, so adding one article
rewrote the closing paragraph of every page after it: a rebuild changed what a reader saw,
and the commit that carried it said something else. The CTA is now pinned per slug in
_build/make_blog.py (CTA_BY_SLUG), and this check proves the served page carries it.

Fails when:
  * a page's CTA is not the one pinned for its slug (a page edited by hand, or a builder
    that still chooses by position),
  * an article has no pin (the build would have to guess),
  * a pin names an article that no longer exists.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, '_build'))
import make_blog as mb  # noqa: E402

CTA = re.compile(r'<section class="card" style="margin-top:40px;text-align:center">\s*'
                 r'<h2 style="margin-top:0">(.*?)</h2>\s*<p>(.*?)</p>', re.S)


def main():
    arts = mb.load_articles()
    slugs = [a['slug'] for a in arts]
    bad = []

    for slug in slugs:
        if slug not in mb.CTA_BY_SLUG:
            bad.append('%s: no CTA pinned (add it to CTA_BY_SLUG)' % slug)
            continue
        path = os.path.join(ROOT, 'blog', slug + '.html')
        if not os.path.exists(path):
            bad.append('%s: page missing' % slug)
            continue
        m = CTA.search(open(path, encoding='utf-8').read())
        if not m:
            bad.append('%s: no CTA block found in the page' % slug)
            continue
        want = mb.CTAS[mb.CTA_BY_SLUG[slug]]
        got = (m.group(1).strip(), m.group(2).strip())
        if got != want:
            bad.append('%s: page says %r / %r, pinned is %r / %r'
                       % (slug, got[0], got[1], want[0], want[1]))

    for slug in mb.CTA_BY_SLUG:
        if slug not in slugs:
            bad.append('%s: pinned but no such article' % slug)

    if bad:
        print('FAIL: %d CTA problem(s)' % len(bad))
        for b in bad:
            print('   ', b)
        return 1
    print('cta ok - %d article(s) carry the CTA pinned to their slug' % len(slugs))
    return 0


if __name__ == '__main__':
    sys.exit(main())
