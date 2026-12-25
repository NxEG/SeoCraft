#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The number of articles on the blog index is counted, never typed.

blog.html said «56 مقالًا» while the page carried 61 cards and the sitemap 61 blog URLs.
The counter is a number a reader trusts and nobody re-counts, so it drifts silently: it
was wrong for at least a day before anyone noticed. The page already fixes itself in the
browser with a script that counts the cards, but the static number is what a reader with
no JavaScript sees - and what search engines index.

Two modes:
  python3 scripts/sync_post_count.py          # write the real count into the page
  python3 scripts/sync_post_count.py --check  # fail if the page disagrees with its cards
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'blog.html')
CARD = re.compile(r'<li><a href="/blog/[^"]*"')
NUM = re.compile(r'(id="postCount">)(\d+)(<)')


def counts():
    html = open(PAGE, encoding='utf-8').read()
    cards = len(CARD.findall(html))
    m = NUM.search(html)
    shown = int(m.group(2)) if m else None
    return html, cards, shown


def main():
    html, cards, shown = counts()
    if '--check' in sys.argv:
        if shown != cards:
            print('FAIL blog.html says %s article(s) and carries %d card(s)' % (shown, cards))
            print('     run: python3 scripts/sync_post_count.py')
            return 1
        print('post count ok: %d cards, page says %d' % (cards, shown))
        return 0
    if shown == cards:
        print('post count already right: %d' % cards)
        return 0
    html = NUM.sub(lambda m: m.group(1) + str(cards) + m.group(3), html, count=1)
    open(PAGE, 'w', encoding='utf-8').write(html)
    print('post count %s -> %d' % (shown, cards))
    return 0


if __name__ == '__main__':
    sys.exit(main())
