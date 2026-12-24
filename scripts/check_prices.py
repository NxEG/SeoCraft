#!/usr/bin/env python3
"""Fail when a price the markup declares is not shown, or when the two drift apart.

Why this exists: on 22 Dec 2026 a structured-data commit changed the JSON-LD on
twelve pages and moved their sitemap lastmod without touching a word the visitor
reads. That is only safe to ignore in the freshness check while the prices are
guarded somewhere else. This is that guard.

It asks three questions about every page that declares a price:
  1. Is every declared price visible in the text the visitor reads?
  2. Did a declared price change while the visible prices did not?
  3. Did a visible price change while the declared prices did not?

Change detection compares the working tree against origin/main (falling back to
HEAD), the same reference the sitemap freshness check uses.
"""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pages():
    out = []
    for pat in ("*.html", "blog/*.html"):
        out.extend(sorted(glob.glob(os.path.join(ROOT, pat))))
    return out


def ld_blocks(html):
    return re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, flags=re.S)


def declared_prices(html):
    found = set()
    for b in ld_blocks(html):
        for m in re.finditer(r'"price"\s*:\s*"?([0-9][0-9.,]*)"?', b):
            found.add(int(re.sub(r"[,.]", "", m.group(1))[:9]))
    return found


def visible_amounts(html):
    body = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    body = re.sub(r"<style.*?</style>", " ", body, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    # Arabic-Indic digits are the same amount to a reader
    body = body.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    # Any integer, not only one written with thousands separators: the old pattern needed a
    # comma, so a price of 900 could never be found and seooffer.html failed on 24 Dec 2026
    # with "declares price 900 but no such amount is visible" while the page said 900 ريال.
    return {int(m.replace(",", "")) for m in re.findall(r"[0-9][0-9,]*", body)}


def reference(rel):
    for ref in ("origin/main", "HEAD"):
        r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (ref, rel)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    return None


def main():
    bad = []
    checked = 0
    for path in pages():
        rel = os.path.relpath(path, ROOT)
        html = open(path, encoding="utf-8").read()
        dec = declared_prices(html)
        if not dec:
            continue
        checked += 1
        vis = visible_amounts(html)
        prev = reference(rel)
        dec0 = vis0 = None
        if prev is not None:
            dec0, vis0 = declared_prices(prev), visible_amounts(prev)
        drift = False
        if dec0:
            if dec != dec0 and vis == vis0:
                bad.append(f"{rel}: declared prices changed {sorted(dec0)} -> {sorted(dec)} "
                           f"but the visible amounts did not")
                drift = True
            elif vis != vis0 and dec == dec0:
                bad.append(f"{rel}: visible amounts changed {sorted(vis0)} -> {sorted(vis)} "
                           f"but the declared prices did not")
                drift = True
        if not drift:
            for pr in sorted(dec - vis):
                bad.append(f"{rel}: declares price {pr} but no such amount is visible on the page")
    if bad:
        for b in bad:
            print("FAIL:", b)
        sys.exit(1)
    print(f"prices ok: {checked} page(s) declare a price, every declared price is visible, no drift between markup and text")


if __name__ == "__main__":
    main()
