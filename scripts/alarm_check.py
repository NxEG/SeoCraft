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
import subprocess
import sys
import urllib.request

# The live asafractions site is NxEG/asafractions (created 8 Dec 2026). NxEG/As-A-Fraction
# is the 2024 repo that still holds the custom-domain claim on asafractions.com and has not
# been pushed to since 10 Nov 2024 - watching it reported a stale site that was in fact
# publishing every day from the other repo.
# The daily paths do not run in a workflow: prices, the backlink log and the rest are driven
# from inside the agents, so a repo whose pages are green can still have a path that stopped
# weeks ago and nothing on GitHub would say so. These two are the ones with a record file that
# can be read and dated; the others have no such record and are not guessed at here.
# Read through a local clone, never the contents API: that API shares one hourly quota with
# every other agent, and reading six files a day from it took the quota to zero on 28 Dec 2026.
DAILY_PATHS = [
    {"name": "price refresh", "repo": "NxEG/yes999-coupons",
     "file": "data/price-reads.json", "list": "reads", "field": "date", "due_hour": 22},
    {"name": "backlink log", "repo": "NxEG/qatretasal-backlinks",
     "file": "data.json", "list": "entries", "field": "date", "due_hour": 22},
]
CLONES = os.path.expanduser("~/.cache/alarm-clones")


def clone_dir(full, token):
    """A shallow clone per repo, refreshed with git pull. Returns its path or raises."""
    dest = os.path.join(CLONES, full.replace("/", "__"))
    url = "https://x-access-token:%s@github.com/%s.git" % (token, full)
    if not os.path.isdir(os.path.join(dest, ".git")):
        os.makedirs(CLONES, exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", "-q", url, dest], check=True,
                       capture_output=True, timeout=180)
    else:
        subprocess.run(["git", "-C", dest, "pull", "--ff-only", "-q"], check=True,
                       capture_output=True, timeout=180,
                       env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    return dest


def daylog_note(path):
    """What the record itself says about today, if it says anything.

    A daily path can be paused for a real reason - a link-building target stopped for looking
    like spam, a rewrite waiting for the user's approval on the words - and on 29 Dec 2026 the
    backlink log had no row for exactly that reason. "No row today" is still the right alarm;
    "the path is dead" is a claim the record may contradict. So the alarm carries the record's
    own note, and without one it says what to check rather than what it concluded.
    """
    try:
        doc = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(doc, dict):
        return None
    log = doc.get("daylog")
    entries = log if isinstance(log, list) else ([log] if isinstance(log, dict) else [])
    for e in reversed(entries):
        if isinstance(e, dict):
            text = " ".join(str(e.get(k, "")) for k in ("date", "status", "reason", "note"))
            if text.strip():
                return text.strip()[:200]
        elif str(e).strip():
            return str(e).strip()[:200]
    return None


def newest_date(path, list_key, field):
    doc = json.load(open(path, encoding="utf-8"))
    rows = doc[list_key] if isinstance(doc, dict) else doc
    dates = [r.get(field) for r in rows if isinstance(r, dict) and r.get(field)]
    if not dates:
        return None, 0
    return max(dates), len(dates)


def daylog_today(path, today):
    """Today's own line in the record, if the record carries one."""
    try:
        doc = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    log = doc.get("daylog") if isinstance(doc, dict) else None
    entries = log if isinstance(log, list) else ([log] if isinstance(log, dict) else [])
    for e in reversed(entries):
        if isinstance(e, dict) and str(e.get("date", ""))[:10] == today:
            return e
    return None


def submission_today(entry):
    """Did this path send anything today? attempts count, and so does a pending status.

    Why this exists (1 Jan 2027): the backlink path sent one submission at 13:37 and its record
    had no `entries` row for the day, because a submission that is pending is not yet a published
    link. The alarm read "no row" as "the path is stopped" and reported a path that had worked.
    The question that matters is "did anything go out today", and the record answers it in the
    day's own line - attempts and status - not only in the published entries.
    """
    if not isinstance(entry, dict):
        return False
    try:
        if int(entry.get("attempts") or 0) > 0:
            return True
    except (TypeError, ValueError):
        pass
    status = str(entry.get("status") or "").strip().lower()
    return status in ("pending", "submitted", "published", "sent", "accepted", "in review")


def check_paths(bad, now_local):
    """A path that has not written a row dated today by its due hour is an alarm."""
    for p in DAILY_PATHS:
        try:
            d = clone_dir(p["repo"], TOKEN)
            newest, rows = newest_date(os.path.join(d, p["file"]), p["list"], p["field"])
        except Exception as e:
            bad.append("%s: record not readable (%s)" % (p["name"], str(e)[:60]))
            continue
        if newest is None:
            bad.append("%s: record holds 0 dated row(s), so nothing says it ran" % p["name"])
            continue
        age = (now_local.date() - datetime.date.fromisoformat(newest)).days
        line = "%-16s newest %s (%dd ago) %d row(s)" % (p["name"], newest, age, rows)
        # Two days behind is late whatever the clock says. Without that half the rule, a path
        # that missed a whole day went quiet again at midnight and stayed quiet until the next
        # due hour - 22 hours of silence over a record that was already a day stale.
        late = age >= 2 or (age == 1 and now_local.hour >= p["due_hour"])
        if late:
            today_entry = daylog_today(os.path.join(d, p["file"]), now_local.date().isoformat())
            if submission_today(today_entry):
                print("%s: no entry dated today, but the day's own line says a submission went "
                      "out (%s)" % (p["name"],
                                    ", ".join("%s=%s" % (k, today_entry.get(k))
                                              for k in ("attempts", "status") if k in today_entry)))
                continue
            note = daylog_note(os.path.join(d, p["file"]))
            if note:
                bad.append("%s: no submission sent today and no row dated today%s (newest %s, %dd ago) - the record says: %s"
                           % (p["name"],
                              " by %02d:00" % p["due_hour"] if age == 1 else "",
                              newest, age, note))
            else:
                bad.append("%s: no submission sent today and no row dated today%s (newest %s, %dd ago) - check whether this "
                           "path is paused awaiting approval before calling it dead"
                           % (p["name"],
                              " by %02d:00" % p["due_hour"] if age == 1 else "",
                              newest, age))
        else:
            print(line)


WATCH = ["NxEG/Prayer-times", "NxEG/SeoCraft", "NxEG/yes999-coupons",
         "NxEG/qannas-aljadeed", "NxEG/asafractions", "NxEG/nxeg.github.io"]


TOKEN = ""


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
    ap.add_argument("--now", help="local 'YYYY-MM-DDTHH:MM' for a replay of the path check")
    ap.add_argument("--no-paths", action="store_true",
                    help="skip the daily-path check (the repo cases in tests/alarm_cases.py "
                         "assert about repos only)")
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
    global TOKEN
    TOKEN = token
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
    if not a.no_paths:
        check_paths(bad, datetime.datetime.fromisoformat(a.now) if a.now else datetime.datetime.now())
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
