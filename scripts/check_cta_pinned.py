#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every article's closing call to action must be the one pinned to its slug.

The CTA used to be chosen by the article's alphabetical position, so inserting one article
rewrote the closing paragraph of every page after it: a rebuild changed what a reader saw,
and the commit that carried it described something else. The CTA is now pinned per slug in
_build/cta_pins.json, and this check proves the served page carries it.

Reads the pins, the article registries and the pages only. It must not import the
generator: that pulls the build tooling from a local path and does not run on a clean
checkout.

Fails when a page's CTA is not its pin, when a registered article has no pin (the build
would have to guess), or when a pin names an article that is not in the registries.
"""
import ast
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINS = os.path.join(ROOT, '_build', 'cta_pins.json')
CTA = re.compile(r'<section class="card" style="margin-top:40px;text-align:center">\s*'
                 r'<h2 style="margin-top:0">(.*?)</h2>\s*<p>(.*?)</p>', re.S)


def registered_slugs():
    """Every article slug in _build/blog_*.py, read as source, not imported."""
    slugs = set()
    for path in sorted(glob.glob(os.path.join(ROOT, '_build', 'blog_*.py'))):
        tree = ast.parse(open(path, encoding='utf-8').read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                for k, v in zip(node.keys, node.values):
                    if isinstance(k, ast.Constant) and k.value == 'slug' \
                            and isinstance(v, ast.Constant) and isinstance(v.value, str):
                        slugs.add(v.value)
    return slugs


def main():
    data = json.load(open(PINS, encoding='utf-8'))
    ctas = [(c['heading'], c['body']) for c in data['ctas']]
    pins = data['pins']
    registered = registered_slugs()
    bad = []

    for slug in sorted(registered - set(pins)):
        bad.append('%s: article has no CTA pinned' % slug)
    for slug in sorted(set(pins) - registered):
        bad.append('%s: pinned but no such article' % slug)

    for slug, idx in sorted(pins.items()):
        if not 0 <= idx < len(ctas):
            bad.append('%s: pinned to CTA %d, which does not exist' % (slug, idx))
            continue
        path = os.path.join(ROOT, 'blog', slug + '.html')
        if not os.path.exists(path):
            bad.append('%s: pinned but the page does not exist' % slug)
            continue
        m = CTA.search(open(path, encoding='utf-8').read())
        if not m:
            bad.append('%s: no CTA block found in the page' % slug)
            continue
        got = (m.group(1).strip(), m.group(2).strip())
        if got != ctas[idx]:
            bad.append('%s: page says %r / %r, pinned is %r / %r'
                       % (slug, got[0], got[1], ctas[idx][0], ctas[idx][1]))

    if bad:
        print('FAIL: %d CTA problem(s)' % len(bad))
        for b in bad:
            print('   ', b)
        return 1
    print('cta ok - %d registered article(s) carry the CTA pinned to their slug' % len(registered))
    return 0


if __name__ == '__main__':
    sys.exit(main())
