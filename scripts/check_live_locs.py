#!/usr/bin/env python3
"""Every URL a live sitemap advertises must answer 200 on the live site.

Why this is a separate check and not part of the sitemap guard: the guard reads the tree
before the deploy applies the hold list, so it can be green while the live site advertises a
page that was left out. On 24 Dec 2026 that is exactly what happened - a held page was
dropped from the artifact and its <loc> stayed in the published sitemap, so the live sitemap
carried a 404 and every guard reported ok.

This runs after the deploy, against the site as a visitor sees it.

Run: python3 scripts/check_live_locs.py [--site URL] [--sitemap PATH ...]
"""
import argparse
import re
import time
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "live-loc-check/1.0"}
ATTEMPTS = 3
RETRY_SECONDS = 20


def fetch(url, method="GET", timeout=30):
    req = urllib.request.Request(url, method=method, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as f:
            return f.status, f.read().decode("utf-8", "replace") if method == "GET" else ""
    except Exception as e:
        return getattr(e, "code", 0) or 0, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="https://seocraft.net")
    ap.add_argument("--sitemap", nargs="*", default=["sitemap.xml"])
    a = ap.parse_args()
    site = a.site.rstrip("/")
    bad = []
    total = 0
    saved = []
    for name in a.sitemap:
        code, body = fetch("%s/%s" % (site, name))
        if code != 200:
            bad.append(("%s/%s" % (site, name), code, "the sitemap itself"))
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body)
        total += len(locs)
        # A page can be in the sitemap before the edge has it: the deploy finishes, the
        # artifact is live on the origin, and a URL can still answer 404 for a few seconds.
        # On 25 Dec 2026 that failed the run once, and every check afterwards found 97/97 at
        # 200. The question does not change - every advertised URL must answer 200 - only
        # when we ask it: three passes, 20 seconds apart, then the same failure.
        pending = locs
        for attempt in range(1, ATTEMPTS + 1):
            with ThreadPoolExecutor(max_workers=8) as ex:
                res = list(ex.map(lambda x: fetch(x, "HEAD"), pending))
            still = [(u, c) for u, (c, _) in zip(pending, res) if c != 200]
            if not still:
                if attempt > 1:
                    print("live locs: settled on attempt %d (%ds after the deploy)"
                          % (attempt, (attempt - 1) * RETRY_SECONDS))
                    saved.append(attempt)
                break
            if attempt == ATTEMPTS:
                for u, c in still:
                    bad.append((u, c, "advertised in %s" % name))
            else:
                print("live locs: %d URL(s) not 200 yet on attempt %d, retrying in %ds"
                      % (len(still), attempt, RETRY_SECONDS))
                time.sleep(RETRY_SECONDS)
                pending = [u for u, _ in still]
    for u, c, why in bad:
        print("FAIL: %s answers %s (%s)" % (u, c, why))
    print("live locs: %d checked, %d not answering 200" % (total, len(bad)))
    # One line to count across runs: how often the retry rescued the run, and how often the
    # URLs were still not up after the last pass. Read from the job log, never estimated.
    print("live locs: retry summary saved=%d failed=%d attempts=%d"
          % (len(saved), len(bad), ATTEMPTS))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
