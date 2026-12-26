#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every figure a price article prints must be in the page it was read from.

Why this lives in the repo: the first version of this check sat in a scratch
directory and disappeared when the environment reset, which is the same as never
having had a guard. A guard that is not committed is not a guard.

The fixture names the saved source text and the exact strings the article prints.
Each string has to appear in that text. A figure that was read once and typed from
memory later fails here, which is the whole point.

Usage: python3 scripts/price_source_check.py _build/price/surfer.json
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def check_table(fix, src):
    """A number can be in the source and still be in the wrong row.

    The first version of this check asked only whether each figure appeared somewhere in
    the source page. On 25 Dec 2026 the Pages column of the Surfer table was shifted by
    one row (Standard printed 200, Pro printed 500) and every figure it printed was
    present in the source, so the check passed and the page went live wrong. Presence is
    not placement. This reads the plan table out of the built article and compares each
    row with the value that belongs to that plan.
    """
    t = fix.get('table')
    if not t:
        return []
    bad = []
    seq = t.get('source_sequence') or []
    pos = -1
    for item in seq:
        nxt = src.find(item, pos + 1)
        if nxt < 0:
            bad.append('source does not show %r after the previous row' % item)
        else:
            pos = nxt
    art_path = os.path.join(ROOT, t['article'])
    if not os.path.isfile(art_path):
        # first build: the page does not exist yet. The row check runs again after the
        # build (and in the deploy), so a shifted row cannot slip through on a rebuild.
        print('  TABLE: %s does not exist yet, row check skipped on this pass' % t['article'])
        return bad
    art = open(art_path, encoding='utf-8').read()
    rows = re.findall(r'<tr>(.*?)</tr>', art, flags=re.S)
    for plan, cells in t['cells'].items():
        # the plan name may sit in any cell of its row (vendor first, plan second, ...)
        # a key like «Buffer|Essentials» names two cells that must both be in the row:
        # two vendors can share a plan name, and matching the first one silently checks
        # the wrong row
        want = [x.strip() for x in plan.split('|')]
        row = next((r for r in rows
                    if all(any(c.strip() == w for c in re.findall(r'<td>(.*?)</td>', r, flags=re.S))
                           for w in want)), None)
        if row is None:
            bad.append('article has no table row for %s' % plan)
            continue
        for cell in cells:
            if cell not in row:
                bad.append('%s row does not carry %r' % (plan, cell))
    return bad


def self_test():
    """Shift a table row on purpose and require the check to catch it.

    This is the exact defect that shipped on 25 Dec 2026: every figure was in the source,
    every figure was on the page, and the Pages column was one row off. A check that only
    asks "is this number somewhere on the source page" cannot see it; this one must.
    """
    fix = json.load(open(os.path.join(ROOT, '_build', 'price', 'surfer.json'), encoding='utf-8'))
    src = open(os.path.join(ROOT, fix['source']), encoding='utf-8').read()
    art_path = os.path.join(ROOT, fix['table']['article'])
    art = open(art_path, encoding='utf-8').read()
    print('correct article  ->', 'passes' if not check_table(fix, src) else 'FAILS')
    # swap the two cells that were wrong in the real incident
    shifted = art.replace('50 صفحة', '__A__', 1).replace('200 صفحة', '50 صفحة', 1).replace('__A__', '200 صفحة', 1)
    if shifted == art:
        print('self-test could not build the broken copy'); return 1
    import tempfile
    tmp = os.path.join(ROOT, 'blog', '_selftest.html')
    open(tmp, 'w', encoding='utf-8').write(shifted)
    try:
        broken = json.loads(json.dumps(fix))
        broken['table']['article'] = 'blog/_selftest.html'
        bad = check_table(broken, src)
    finally:
        os.remove(tmp)
    print('row shifted by one ->', 'CAUGHT: ' + '; '.join(bad) if bad else 'NOT CAUGHT')
    return 0 if bad else 1


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == '--self-test':
        return self_test()
    if len(sys.argv) < 2:
        print('usage: price_source_check.py <fixture.json> | --self-test')
        return 2
    fix = json.load(open(sys.argv[1], encoding='utf-8'))
    src_path = os.path.join(ROOT, fix['source'])
    if not os.path.isfile(src_path):
        print('REFUSING: source text %s is not in the repo' % fix['source'])
        return 1
    src = open(src_path, encoding='utf-8').read()
    missing = [f for f in fix['figures'] if f not in src]
    # an article that compares two vendors reads two pages: each figure is checked against
    # the page it came from, never against a merged blob where the wrong page could pass it
    for extra in fix.get('also', []):
        ep = os.path.join(ROOT, extra['source'])
        if not os.path.isfile(ep):
            missing.append('%s: source text %s is not in the repo' % (extra['source'], extra['source']))
            continue
        etext = open(ep, encoding='utf-8').read()
        missing += ['%s (not in %s)' % (f, extra['source']) for f in extra['figures'] if f not in etext]
    table_bad = check_table(fix, src)
    print('source: %s (%d chars, read %s)' % (fix['source'], len(src), fix.get('reviewed', '?')))
    print('%d figures checked, %d not found' % (len(fix['figures']), len(missing)))
    for f in missing:
        print('  NOT IN SOURCE: %r' % f)
    for b in table_bad:
        print('  TABLE: %s' % b)
    if missing or table_bad:
        print('REFUSING: a printed figure is not in the page it claims to come from, '
              'or a table row does not carry its own plan\'s numbers')
        return 1
    print('price source check passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
