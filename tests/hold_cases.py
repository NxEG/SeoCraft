#!/usr/bin/env python3
"""Prove the per-page hold works: one rejected page must not stop an approved one.

Two cases, both on a throwaway git repo so "changed in this run" is real history:

  1. a rejected price page and an approved price page in the same commit
     -> the gate exits 0, the approved page publishes with its new text, the rejected page
        keeps the text the site already serves, and it is named in review/hold.txt
  2. a held page whose article body changes again
     -> it stays held, the gate says the new text is NOT published, and the deploy still
        publishes everything else

A gate that has never been shown to hold one page and release another is not a gate.

Run: python3 tests/hold_cases.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GATE = os.path.join(ROOT, "scripts", "check_review_gate.py")
APPLY = os.path.join(ROOT, "scripts", "apply_hold.py")

PAGE = """<html><body><article>
<h1>%s</h1>
<p>%s</p>
<aside class="related"><h2>مقالات ذات صلة</h2><a href="/x">x</a></aside>
</article></body></html>"""

REJECTED_OLD = PAGE % ("أسعار الأداة", "باقة Starter بـ 139 دولار، وباقة Pro بـ 199 دولار.")
REJECTED_NEW = PAGE % ("أسعار الأداة", "باقة Starter بـ 149 دولار، وباقة Pro بـ 209 دولار.")
APPROVED_OLD = PAGE % ("مقارنة الباقات", "باقة Starter بـ 99 دولار، وباقة Pro بـ 149 دولار.")
APPROVED_NEW = PAGE % ("مقارنة الباقات", "باقة Starter بـ 109 دولار، وباقة Pro بـ 159 دولار.")


def sh(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def make_repo():
    d = tempfile.mkdtemp(prefix="hold-")
    sh(["git", "init", "-q", "-b", "main"], d)
    sh(["git", "config", "user.email", "t@t"], d)
    sh(["git", "config", "user.name", "t"], d)
    os.makedirs(os.path.join(d, "review"), exist_ok=True)
    open(os.path.join(d, "rejected.html"), "w", encoding="utf-8").write(REJECTED_OLD)
    open(os.path.join(d, "approved.html"), "w", encoding="utf-8").write(APPROVED_OLD)
    open(os.path.join(d, "review", "approved.json"), "w", encoding="utf-8").write('{"pages": {}}')
    open(os.path.join(d, "review", "hold.txt"), "w", encoding="utf-8").write(
        "# pages held from publishing\n")
    sh(["git", "add", "-A"], d)
    sh(["git", "commit", "-qm", "base"], d)
    return d, sh(["git", "rev-parse", "HEAD"], d).stdout.strip()


def gate(d, base, mode="--hold"):
    return sh(["python3", GATE, mode, "--base", base], d)


def apply(d, base):
    return sh(["python3", APPLY, "--base", base], d)


def approve(d, rel, base):
    """Record an approval for the page's current body, the way a person would after a verdict."""
    h = sh(["python3", GATE, "--hash", rel], d).stdout.split()[0]
    os.makedirs(os.path.join(d, "review"), exist_ok=True)
    json.dump({"pages": {rel: [{"reviewer": "independent-reviewer", "verdict": "pass",
                                "reviewed_at": "2026-12-24",
                                "evidence_message_id": "agentmsg-TEST",
                                "content_sha256": h}]}},
              open(os.path.join(d, "review", "approved.json"), "w", encoding="utf-8"),
              ensure_ascii=False)


def main():
    bad = 0

    # case 1: rejected and approved in the same commit
    d, base = make_repo()
    open(os.path.join(d, "rejected.html"), "w", encoding="utf-8").write(REJECTED_NEW)
    open(os.path.join(d, "approved.html"), "w", encoding="utf-8").write(APPROVED_NEW)
    approve(d, "approved.html", base)
    g = gate(d, base)
    a = apply(d, base)
    hold = open(os.path.join(d, "review", "hold.txt"), encoding="utf-8").read()
    rejected_now = open(os.path.join(d, "rejected.html"), encoding="utf-8").read()
    approved_now = open(os.path.join(d, "approved.html"), encoding="utf-8").read()
    checks = [
        ("the build passes with one page held", g.returncode == 0, "exit %d" % g.returncode),
        ("the approved page publishes its new text", approved_now == APPROVED_NEW, ""),
        ("the rejected page keeps its published text", rejected_now == REJECTED_OLD, ""),
        ("the rejected page is named in hold.txt", "rejected.html" in hold, hold.strip()),
        ("the approved page is not on hold", "approved.html" not in hold, ""),
        ("apply_hold reports the restore", "rejected.html" in a.stdout, a.stdout.strip()[:120]),
    ]
    for name, ok, detail in checks:
        print("%-5s %s%s" % ("ok" if ok else "WRONG", name, "" if ok else "   " + detail))
        bad += 0 if ok else 1

    # case 2: the held page changes again. The hold list is committed first, because that is
    # what the record job does after a deploy: a hold from an earlier run is a decision, and
    # the next run has to see it as one.
    sh(["git", "add", "-A"], d)
    sh(["git", "commit", "-qm", "hold list after the first deploy"], d)
    base = sh(["git", "rev-parse", "HEAD"], d).stdout.strip()
    open(os.path.join(d, "rejected.html"), "w", encoding="utf-8").write(
        PAGE % ("أسعار الأداة", "باقة Starter بـ 159 دولار، وباقة Pro بـ 219 دولار."))
    g2 = gate(d, base)
    checks2 = [
        ("the build still passes", g2.returncode == 0, "exit %d" % g2.returncode),
        ("it says the new text is not published", "STILL HELD" in g2.stdout,
         g2.stdout.strip().splitlines()[-1] if g2.stdout.strip() else "no output"),
    ]
    for name, ok, detail in checks2:
        print("%-5s %s%s" % ("ok" if ok else "WRONG", name, "" if ok else "   " + detail))
        bad += 0 if ok else 1

    # case 3: the page is approved, so it leaves the hold and publishes
    approve(d, "rejected.html", base)
    g3 = gate(d, base)
    a3 = apply(d, base)
    hold3 = open(os.path.join(d, "review", "hold.txt"), encoding="utf-8").read()
    checks3 = [
        ("an approved page leaves the hold", "rejected.html" not in hold3, hold3.strip()),
        ("and publishes its new text", "219" in open(os.path.join(d, "rejected.html"),
                                                     encoding="utf-8").read(), ""),
        ("with the build green", g3.returncode == 0 and a3.returncode == 0, ""),
    ]
    for name, ok, detail in checks3:
        print("%-5s %s%s" % ("ok" if ok else "WRONG", name, "" if ok else "   " + detail))
        bad += 0 if ok else 1

    shutil.rmtree(d, ignore_errors=True)
    print("%d case(s) wrong" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
