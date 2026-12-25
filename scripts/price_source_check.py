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
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) < 2:
        print('usage: price_source_check.py <fixture.json>')
        return 2
    fix = json.load(open(sys.argv[1], encoding='utf-8'))
    src_path = os.path.join(ROOT, fix['source'])
    if not os.path.isfile(src_path):
        print('REFUSING: source text %s is not in the repo' % fix['source'])
        return 1
    src = open(src_path, encoding='utf-8').read()
    missing = [f for f in fix['figures'] if f not in src]
    print('source: %s (%d chars, read %s)' % (fix['source'], len(src), fix.get('reviewed', '?')))
    print('%d figures checked, %d not found' % (len(fix['figures']), len(missing)))
    for f in missing:
        print('  NOT IN SOURCE: %r' % f)
    if missing:
        print('REFUSING: a printed figure is not in the page it claims to come from')
        return 1
    print('price source check passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
