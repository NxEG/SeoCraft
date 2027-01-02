#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The reading time a page shows must be the one its own text produces.

«قراءة في N دقائق» is a measurement of the article, not a claim about anything else, so it
stays derived: if the text changes the number must change with it. That also means nobody
may type a number in by hand, and no page may keep a number its text no longer supports.

The rule the generator uses (same formula, same inputs): body + lead + h1, divided by 200,
rounded, and never below 4.

Reads the article registries and the pages; it does not import the generator, which pulls
the build tooling from a local path and does not run on a clean checkout.
"""
import ast
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOWN = re.compile(r'قراءة في (\d+) دقائق')


def articles():
    for path in sorted(glob.glob(os.path.join(ROOT, '_build', 'blog_*.py'))):
        tree = ast.parse(open(path, encoding='utf-8').read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                keys = [k.value for k in node.keys if isinstance(k, ast.Constant)]
                if 'slug' in keys:
                    try:
                        yield ast.literal_eval(node)
                    except (ValueError, SyntaxError) as exc:
                        raise SystemExit('%s: cannot read the article data (%s)' % (path, exc))


def words(art):
    n = 0
    for kind, val in art['body']:
        if kind == 'ul':
            n += sum(len(x.split()) for x in val)
        else:
            n += len(val.split())
    return n + len(art['lead'].split()) + len(art['h1'].split())


def main():
    bad, seen = [], 0
    for art in articles():
        slug = art['slug']
        seen += 1
        want = max(4, round(words(art) / 200))
        path = os.path.join(ROOT, 'blog', slug + '.html')
        if not os.path.exists(path):
            bad.append('%s: page missing' % slug)
            continue
        m = SHOWN.search(open(path, encoding='utf-8').read())
        if not m:
            bad.append('%s: the page shows no reading time' % slug)
            continue
        got = int(m.group(1))
        if got != want:
            bad.append('%s: page says %d minutes, its text gives %d (%d words)'
                       % (slug, got, want, words(art)))

    if bad:
        print('FAIL: %d reading-time problem(s)' % len(bad))
        for b in bad:
            print('   ', b)
        return 1
    print('reading time ok - %d article(s) show the minutes their own text gives' % seen)
    return 0


if __name__ == '__main__':
    sys.exit(main())
