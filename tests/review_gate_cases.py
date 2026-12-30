#!/usr/bin/env python3
"""The review gate must fail on the case it exists for, and pass the cases it should.

Six cases, each on a throwaway git repo so the "changed in this run" question is real
history and not a mock. A gate that has never been shown to fail is not a gate.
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

PRICE_PAGE = """<html><body><article>
<h1>أسعار الأداة</h1>
<p>باقة Starter بـ 139 دولار شهريًا، وباقة Pro بـ 199 دولار شهريًا.</p>
</article></body></html>"""

PLAIN_PAGE = """<html><body><article>
<h1>ما هو السيو</h1><p>شرح بسيط بدون أسعار.</p>
</article></body></html>"""


def sh(cmd, cwd, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit("command failed: %s\n%s\n%s" % (cmd, r.stdout, r.stderr))
    return r


def make_repo(files):
    d = tempfile.mkdtemp(prefix="rg-")
    sh(["git", "init", "-q", "-b", "main"], d)
    sh(["git", "config", "user.email", "t@t"], d)
    sh(["git", "config", "user.name", "t"], d)
    for rel, content in files.items():
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True) if os.path.dirname(p) else None
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
    sh(["git", "add", "-A"], d)
    sh(["git", "commit", "-qm", "base"], d)
    base = sh(["git", "rev-parse", "HEAD"], d).stdout.strip()
    return d, base


def run_gate(d, base):
    return sh(["python3", GATE, "--base", base], d, check=False)


def approval(d, rel, sha, verdict="pass"):
    os.makedirs(os.path.join(d, "review"), exist_ok=True)
    with open(os.path.join(d, "review", "approved.json"), "w", encoding="utf-8") as f:
        json.dump({"pages": {rel: [{
            "reviewer": "independent-reviewer",
            "verdict": verdict,
            "reviewed_at": "2026-12-23",
            "evidence_message_id": "agentmsg-TEST",
            "content_sha256": sha,
        }]}}, f, ensure_ascii=False)


def current_hash(d, rel):
    out = sh(["python3", GATE, "--hash", rel], d).stdout.strip()
    return out.split()[0]


def commit(d, msg="change"):
    sh(["git", "add", "-A"], d)
    sh(["git", "commit", "-qm", msg], d)


cases = []


def case(name, want_fail):
    def deco(fn):
        cases.append((name, want_fail, fn))
        return fn
    return deco


@case("a price page changes with no review entry", True)
def _(d, base):
    with open(os.path.join(d, "blog/price.html"), "a", encoding="utf-8") as f:
        f.write("<p>وسعر باقة Business 299 دولار.</p>")
    return d, base


@case("the same change, approved with the text's own hash", False)
def _(d, base):
    with open(os.path.join(d, "blog/price.html"), "a", encoding="utf-8") as f:
        f.write("<p>وسعر باقة Business 299 دولار.</p>")
    approval(d, "blog/price.html", current_hash(d, "blog/price.html"))
    return d, base


@case("a page with no prices changes", False)
def _(d, base):
    with open(os.path.join(d, "blog/plain.html"), "a", encoding="utf-8") as f:
        f.write("<p>سطر جديد.</p>")
    return d, base


@case("the text changes after the review that passed it", True)
def _(d, base):
    with open(os.path.join(d, "blog/price.html"), "a", encoding="utf-8") as f:
        f.write("<p>وسعر باقة Business 299 دولار.</p>")
    approval(d, "blog/price.html", current_hash(d, "blog/price.html"))
    with open(os.path.join(d, "blog/price.html"), "a", encoding="utf-8") as f:
        f.write("<p>والمساحة 5 جيجا.</p>")
    return d, base


@case("a new price page appears", True)
def _(d, base):
    os.makedirs(os.path.join(d, "blog"), exist_ok=True)
    with open(os.path.join(d, "blog/new-price.html"), "w", encoding="utf-8") as f:
        f.write(PRICE_PAGE)
    return d, base


@case("a price changes only inside the structured data", True)
def _(d, base):
    page = os.path.join(d, "blog/price.html")
    html = open(page, encoding="utf-8").read()
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Offer",'
          '"price":"139","priceCurrency":"SAR"}</script>')
    html = html.replace("</body>", ld + "</body>")
    open(page, "w", encoding="utf-8").write(html)
    return d, base


@case("the structured data declares a price the page does not show", True)
def _(d, base):
    page = os.path.join(d, "blog/price.html")
    html = open(page, encoding="utf-8").read()
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Offer",'
          '"price":"9999","priceCurrency":"SAR"}</script>')
    html = html.replace("</body>", ld + "</body>")
    open(page, "w", encoding="utf-8").write(html)
    approval(d, "blog/price.html", current_hash(d, "blog/price.html"))
    return d, base


LD_COMPACT = ('<script type="application/ld+json">{"@context":"https://schema.org",'
              '"@type":"Offer","price":"139","priceCurrency":"SAR"}</script>')
LD_SPACED = ('<script type="application/ld+json">{"@context": "https://schema.org", '
             '"@type": "Offer", "price": "139", "priceCurrency": "SAR"}</script>')


def ld_page(d, block):
    page = os.path.join(d, "blog/price.html")
    html = open(page, encoding="utf-8").read().replace("</body>", block + "</body>")
    open(page, "w", encoding="utf-8").write(html)


@case("only the whitespace inside the structured data changes", False)
def _(d, base):
    # Spacing is not content. A reviewer approves what the page says, not how the JSON is
    # printed, so re-serialising the same block must not ask for a second review.
    ld_page(d, LD_COMPACT)
    approval(d, "blog/price.html", current_hash(d, "blog/price.html"))
    page = os.path.join(d, "blog/price.html")
    html = open(page, encoding="utf-8").read().replace(LD_COMPACT, LD_SPACED)
    open(page, "w", encoding="utf-8").write(html)
    return d, base


@case("a value changes inside the structured data", True)
def _(d, base):
    ld_page(d, LD_COMPACT)
    approval(d, "blog/price.html", current_hash(d, "blog/price.html"))
    page = os.path.join(d, "blog/price.html")
    html = open(page, encoding="utf-8").read().replace('"price":"139"', '"price":"199"')
    open(page, "w", encoding="utf-8").write(html)
    return d, base


@case("a key changes inside the structured data", True)
def _(d, base):
    ld_page(d, LD_COMPACT)
    approval(d, "blog/price.html", current_hash(d, "blog/price.html"))
    page = os.path.join(d, "blog/price.html")
    html = open(page, encoding="utf-8").read().replace('"price":"139"', '"amount":"149"')
    open(page, "w", encoding="utf-8").write(html)
    return d, base


@case("an untouched price page is out of scope", False)
def _(d, base):
    with open(os.path.join(d, "blog/plain.html"), "a", encoding="utf-8") as f:
        f.write("<p>سطر جديد.</p>")
    return d, base


def main():
    failures = 0
    for name, want_fail, fn in cases:
        d, base = make_repo({"blog/price.html": PRICE_PAGE, "blog/plain.html": PLAIN_PAGE})
        d, base = fn(d, base)
        r = run_gate(d, base)
        got_fail = r.returncode != 0
        ok = got_fail == want_fail
        failures += 0 if ok else 1
        print("%-6s %-52s exit %d (wanted %s)" % ("ok" if ok else "WRONG", name, r.returncode,
                                                  "fail" if want_fail else "pass"))
        if not ok:
            print(r.stdout, r.stderr)
        shutil.rmtree(d, ignore_errors=True)
    print("%d case(s) wrong" % failures if failures else "all %d cases behave" % len(cases))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
