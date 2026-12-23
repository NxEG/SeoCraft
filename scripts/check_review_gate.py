#!/usr/bin/env python3
"""No price page or package comparison publishes until an independent reviewer passed it.

Why this exists: on 23 Dec 2026 the Semrush pricing article went live carrying a package
size the page itself contradicted, plus a sentence saying the page does not publish. The
price guard checked the dollar columns and never the prose, so nothing failed. The
independent reviewer found it after publication, and a correction is not a gate.

What it asks: for every page whose visible text changed in this run, does that text carry
prices or package tiers - and if it does, does review/approved.json hold a pass for exactly
that text? The pass is keyed to a hash of the article text, so any later edit needs a new
review. The entry names the reviewer and the message the verdict arrived in, so a person
can trace it.

What it cannot see: whether the reviewer really gave that verdict. The guard proves an
entry exists and matches the text about to publish; it cannot prove who wrote it. That is
why the entry carries the reviewer's message id and why the person publishing is the one
who writes the entry, after the verdict arrives.
"""
import argparse
import glob
import hashlib
import html as htmllib
import json
import os
import re
import subprocess
import sys

def _root():
    """The repo this run is about: the git top level of the working directory.

    The guard is run from the repo root by the workflow and from a throwaway repo by
    tests/review_gate_cases.py, so the directory it lives in is not the answer.
    """
    env = os.environ.get("REVIEW_GATE_ROOT")
    if env:
        return os.path.abspath(env)
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


ROOT = _root()
MANIFEST = os.path.join(ROOT, "review", "approved.json")

# a currency-marked amount, in dollars, riyals or the Arabic words around them
MONEY = re.compile(
    r"(?:\$|USD|SAR|EGP|﷼)\s?[\d٠-٩][\d,.٠-٩]*"
    r"|[\d٠-٩][\d,.٠-٩]*\s?(?:\$|USD|SAR|EGP|﷼|دولار|ريال|جنيه)", re.I)
# a package or a plan, the thing a comparison article compares
TIER = re.compile(r"باق[ةه]|الباقات|package|plan\b|tier|starter|business|enterprise|"
                  r"guru|trend|ستارتر|احترافي|برو\b", re.I)
NUMBER = re.compile(r"(?<![\d.])[\d٠-٩]{2,}(?![\d.])")


def _base_ref():
    """The commit this run compares against: the branch as it was before the run.

    github.event.before on a push (passed in as BASE_REF), otherwise origin/main, which is
    correct when the run's own commit has not happened yet. Same rule as the sitemap guard.
    """
    ref = (os.environ.get("BASE_REF") or "").strip()
    if ref and not re.fullmatch(r"0+", ref):
        return ref
    return None


def _reference_blob(rel, base):
    """The file as the branch had it before this run, or None if it did not have it."""
    for ref in ([base] if base else ["origin/main", "HEAD"]):
        r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (ref, rel)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    return None


def article_text(html):
    """The words a reader sees on the page, with the chrome and the dates taken out.

    The whole body minus head, header, nav and footer: a shared menu changing should not
    invalidate the review of an article nobody touched, but a claim edited into any other
    part of the page still counts. The dateModified value is dropped because moving a date
    is not a change to the text.
    """
    html = re.sub(r"<script[^>]*application/ld\+json[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<head[^>]*>.*?</head>", " ", html, flags=re.S | re.I)
    for tag in ("header", "nav", "footer"):
        html = re.sub(r"<%s[^>]*>.*?</%s>" % (tag, tag), " ", html, flags=re.S | re.I)
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", html)
    text = htmllib.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r'"dateModified"\s*:\s*"[0-9-]{10}"', "", text)


def qualifies(text):
    """Is this a price page or a package comparison? Returns (bool, why)."""
    money = MONEY.findall(text)
    tiers = TIER.findall(text)
    numbers = NUMBER.findall(text)
    if len(money) >= 2:
        return True, "%d prices" % len(money)
    if money and tiers:
        return True, "prices with package tiers"
    if len(tiers) >= 2 and len(numbers) >= 4:
        return True, "package comparison"
    return False, ""


def content_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_manifest():
    if not os.path.exists(MANIFEST):
        return {}
    with open(MANIFEST, encoding="utf-8") as f:
        return json.load(f).get("pages", {})


def pages():
    out = []
    for pat in ("*.html", "blog/*.html"):
        out.extend(sorted(glob.glob(os.path.join(ROOT, pat))))
    return out


def rel_path(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", help="compare against this commit instead of BASE_REF/origin/main")
    ap.add_argument("--hash", nargs="*", metavar="PAGE",
                    help="print the content hash of these pages (or every qualifying page) and exit")
    args = ap.parse_args()

    if args.hash is not None:
        targets = [os.path.join(ROOT, p) for p in args.hash] or pages()
        for p in targets:
            if not os.path.exists(p):
                print("missing:", p)
                continue
            text = article_text(open(p, encoding="utf-8").read())
            ok, why = qualifies(text)
            print("%s  %s%s" % (content_hash(text), rel_path(p), "  [%s]" % why if ok else ""))
        return 0

    base = args.base or _base_ref()
    label = base or "origin/main"
    print("comparing against %s" % label)
    manifest = load_manifest()
    needs, approved, seen = [], [], 0
    for p in pages():
        rel = rel_path(p)
        text = article_text(open(p, encoding="utf-8").read())
        ok, why = qualifies(text)
        if not ok:
            continue
        prev = _reference_blob(rel, base)
        if prev is not None and article_text(prev) == text:
            continue                      # untouched in this run: not this gate's business
        seen += 1
        h = content_hash(text)
        entry = next((e for e in manifest.get(rel, [])
                      if e.get("content_sha256") == h and e.get("verdict") == "pass"
                      and e.get("reviewer") and e.get("evidence_message_id")), None)
        if entry:
            approved.append((rel, entry))
            print("PASS %s - reviewed %s by %s" % (rel, entry.get("reviewed_at", "?"),
                                                   entry["reviewer"]))
        else:
            needs.append((rel, h, why))

    if needs:
        for rel, h, why in needs:
            print("FAIL: %s changed and carries %s, but no independent review passed this text"
                  % (rel, why))
            print("      record the verdict in review/approved.json with content_sha256 %s" % h)
        print("%d price page(s) need review before this can publish" % len(needs))
        sys.exit(1)
    print("%d price page(s) changed, all reviewed" % seen if seen else "no price page changed")


if __name__ == "__main__":
    main()
