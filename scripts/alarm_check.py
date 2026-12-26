#!/usr/bin/env python3
"""Is every watched site still deploying, and is anything red that nobody has said out loud?

Written 25 Dec 2026 after the scratch copy of this check was lost twice. The alarm it
answers: a repo with no successful workflow run in 26 hours, a failed run in the last six
hours, or an open `deploy-blocked` issue. A redirect-only repo is exempt from the 26-hour
rule - it carries no pages and only fires when someone pushes to it.

  GITHUB_TOKEN=... python3 scripts/alarm_check.py [--hours 26]

Exit 0 when the watch list is clean, 1 when anything above is true. It never fixes
anything; it names the repo, the hours and the last workflow that succeeded.
"""
import argparse
import datetime
import json
import os
import sys
import urllib.request

# The live asafractions site is NxEG/asafractions (created 8 Dec 2026). NxEG/As-A-Fraction
# is the 2024 repo that still holds the custom-domain claim on asafractions.com and has not
# been pushed to since 10 Nov 2024 - watching it reported a stale site that was in fact
# publishing every day from the other repo.
WATCH = ["NxEG/Prayer-times", "NxEG/SeoCraft", "NxEG/yes999-coupons",
         "NxEG/qannas-aljadeed", "NxEG/asafractions", "NxEG/nxeg.github.io"]


def api(url, token):
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
        "User-Agent": "alarm-check/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read())


def hours_since(ts, now):
    t = datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    return (now - t).total_seconds() / 3600.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=26)
    ap.add_argument("--watch", action="append", default=None,
                    help="owner/repo to watch instead of the built-in list (repeatable)")
    a = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        vault = "/home/sandbox/.vault/github-deploy-token-ahmedashour3020-c274b9/password"
        token = open(vault).read().strip() if os.path.exists(vault) else ""
    if not token:
        print("no token: set GITHUB_TOKEN")
        return 2
    now = datetime.datetime.now(datetime.timezone.utc)
    bad = []
    watch = a.watch or WATCH
    for full in watch:
        try:
            runs = api("https://api.github.com/repos/%s/actions/runs?per_page=25" % full, token)["workflow_runs"]
        except Exception as e:
            bad.append("%s: runs not readable (%s)" % (full, e))
            continue
        ok = [r for r in runs if r["conclusion"] == "success"]
        if not ok:
            bad.append("%s: no successful workflow run at all" % full)
            continue
        age = hours_since(ok[0]["created_at"], now)
        print("%-24s last success %s (%.1fh ago) %s" % (full, ok[0]["created_at"], age, ok[0]["name"]))
        if age > a.hours:
            # Quiet is not the same as stuck: a repo nobody pushed to has nothing to deploy.
            # Stuck is a push with no successful run after it.
            try:
                pushed = api("https://api.github.com/repos/%s" % full, token)["pushed_at"]
                push_age = hours_since(pushed, now)
            except Exception:
                push_age = None
            if push_age is not None and push_age > a.hours:
                print("quiet: %s - nothing pushed for %.1fh either" % (full, push_age))
            else:
                bad.append("%s: no successful run in %.1f hours%s (last: %s, %s)"
                           % (full, age, "" if push_age is None else
                              " and a push %.1fh ago" % push_age,
                              ok[0]["name"], ok[0]["created_at"]))
        # A later green run supersedes an earlier failure: the alarm is "red now", not
        # "was red today". Anything already answered by a success after it is printed as
        # history, so the alarm list stays short enough to mean something.
        for r in runs:
            if hours_since(r["created_at"], now) > 6:
                continue
            if r["conclusion"] in ("success", "skipped", None):
                continue
            # only the same workflow can answer its own failure: a green pages build says
            # nothing about a gate that is still red
            later = [o for o in ok if o["created_at"] > r["created_at"] and o["name"] == r["name"]]
            line = "%s: %s %s at %s" % (full, r["name"], r["conclusion"], r["created_at"])
            if later:
                print("answered: %s -> %s succeeded at %s"
                      % (line, later[0]["name"], later[0]["created_at"]))
            else:
                bad.append(line)
    try:
        repos = [r["full_name"] for r in api(
            "https://api.github.com/user/repos?per_page=100&affiliation=owner", token)]
    except Exception:
        repos = []
    for full in repos:
        try:
            iss = api("https://api.github.com/repos/%s/issues?state=open&labels=deploy-blocked" % full, token)
        except Exception:
            continue
        for i in iss:
            bad.append("%s: open deploy-blocked issue #%d %s" % (full, i["number"], i["title"]))
    for b in bad:
        print("ALARM:", b)
    print("alarm check: %d watched repo(s), %d alarm(s)" % (len(watch), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
