#!/usr/bin/env python3
"""Put every held page back to the version the site is already serving - or keep it off.

The deploy publishes the working tree, so "do not publish this page yet" has to be applied to
the tree itself:

  * a held page the live site already serves keeps that version: it is restored from the
    commit being deployed over (BASE_REF);
  * a held page the live site does not serve yet is left out of the tree entirely, so a page
    under review cannot go live by being new;
  * either way its <loc> leaves every sitemap in the tree, unless the page is still being
    published. A sitemap that advertises a 404 is worse than a page nobody lists: on
    24 Dec 2026 a held page was left out of the artifact and its loc stayed in the sitemap,
    so the live sitemap advertised a 404 while the guard reported ok, because the guard read
    the tree before the hold was applied.

Run: python3 scripts/apply_hold.py [--base SHA] [--offline]
"""
import argparse
import os
import re
import subprocess
import sys
import urllib.request

SITE = "https://seocraft.net"


def _root():
    env = os.environ.get("REVIEW_GATE_ROOT")
    if env:
        return os.path.abspath(env)
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


ROOT = _root()
HOLD = os.path.join(ROOT, "review", "hold.txt")
SITEMAPS = ("sitemap.xml", "articles.xml", "cities.xml")


def base_ref(explicit=None):
    ref = (explicit or os.environ.get("BASE_REF") or "").strip()
    if ref and not re.fullmatch(r"0+", ref):
        return ref
    for candidate in ("origin/main", "HEAD"):
        r = subprocess.run(["git", "-C", ROOT, "rev-parse", "--verify", candidate],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return candidate
    return None


def load_hold():
    if not os.path.exists(HOLD):
        return []
    out = []
    for line in open(HOLD, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if line and line not in out:
            out.append(line)
    return out


def published(rel, base):
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (base, rel)],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def last_approved(rel, base):
    """The newest version of this page up to `base` whose text carries an approved review.

    Restoring a held page from `base` alone is wrong when the commit being deployed over was
    itself never deployed: on 26 Dec 2026 the deploy of 8938152 was refused by check_dates.py,
    so its ssl-certificates-prices (unreviewed) became the base for the next deploy and
    apply_hold put it live. A held page must show the last version a reviewer passed.
    """
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    try:
        import check_review_gate as gate
    except Exception:
        return None
    entries = gate.load_manifest().get(rel, [])
    wanted = {e.get("content_sha256") for e in entries if e.get("verdict") == "pass"}
    if not wanted:
        return None
    shas = subprocess.run(["git", "-C", ROOT, "log", "--format=%h", base, "--", rel],
                          capture_output=True, text=True).stdout.split()
    for sha in shas[:60]:
        blob = published(rel, sha)
        if blob is None:
            continue
        if (gate.content_hash(gate.page_payload(blob)) in wanted
                or gate.content_hash(gate.legacy_payload(blob)) in wanted):
            return blob
    return None


def live_status(rel):
    url = "%s/%s" % (SITE, rel)
    try:
        req = urllib.request.Request(url, method="HEAD",
                                     headers={"User-Agent": "apply-hold/1.0"})
        with urllib.request.urlopen(req, timeout=20) as f:
            return f.status
    except Exception as e:
        return getattr(e, "code", 0) or 0


def url_for(rel):
    rel = rel[:-5] if rel.endswith(".html") else rel
    if rel == "index":
        return SITE + "/"
    return "%s/%s" % (SITE, rel)


def drop_locs(urls):
    """Remove the <url> block for each URL from every sitemap in the tree."""
    dropped = []
    for name in SITEMAPS:
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        s = open(path, encoding="utf-8").read()
        orig = s
        for u in urls:
            s = re.sub(r"<url>\s*<loc>%s</loc>.*?</url>\s*" % re.escape(u), "", s, flags=re.S)
        if s != orig:
            open(path, "w", encoding="utf-8").write(s)
            dropped.append(name)
    return dropped


def drop_cards(rels):
    """Remove the blog-index card of every page that is left out of the deploy.

    On 26 Dec 2026 a held page was removed from the tree and from the sitemap, and its
    card stayed in blog.html with the count still raised: the live index linked to a 404
    for a whole deploy. A hold that leaves a visible trace has not held anything.
    """
    path = os.path.join(ROOT, "blog.html")
    if not os.path.exists(path):
        return 0
    html = open(path, encoding="utf-8").read()
    removed = 0
    for rel in rels:
        slug = os.path.basename(rel)
        if slug.endswith(".html"):
            slug = slug[:-5]
        pat = re.compile(r'<li><a href="/blog/%s">.*?</li>' % re.escape(slug), re.S)
        html, n = pat.subn("", html)
        removed += n
    if removed:
        open(path, "w", encoding="utf-8").write(html)
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "sync_post_count.py")])
    return removed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", help="restore from this commit instead of BASE_REF/origin/main")
    ap.add_argument("--offline", action="store_true",
                    help="do not ask the live site; treat every held page as new")
    a = ap.parse_args()
    base = base_ref(a.base)
    held = load_hold()
    if not held:
        print("no page on hold: the deploy publishes the working tree as it is")
        return 0
    if not base:
        print("no base commit to restore from: refusing to publish a held page")
        return 1

    restored, removed, missing, drop = [], [], [], []
    for rel in held:
        path = os.path.join(ROOT, rel)
        # offline (tests, or a run with no network): a page the base commit already had counts
        # as published, because that is the only evidence available
        if a.offline:
            was_live = published(rel, base) is not None
        else:
            was_live = live_status(rel) == 200
        if was_live:
            old = last_approved(rel, base) or published(rel, base)
            if old is None:
                missing.append(rel)
                continue
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(old)
            restored.append(rel)
            continue
        # not live yet: a page under review does not go live by being new
        if os.path.exists(path):
            os.remove(path)
        removed.append(rel)
        drop.append(url_for(rel))

    for rel in restored:
        print("held: %s keeps the version the site already serves" % rel)
    for rel in removed:
        print("held: %s is not live yet and is left out of the deploy" % rel)
    for rel in missing:
        print("held: %s is live but %s does not have it; left as it is" % (rel, base))

    if removed:
        cards = drop_cards(removed)
        if cards:
            print("blog index: removed %d card(s) of held page(s) and recounted" % cards)

    dropped = drop_locs(drop)
    for name in dropped:
        print("sitemap: dropped the loc of every page left out (%s)" % name)

    # a loc whose page is not in the tree is a loc that answers 404: drop those too, whatever
    # put them there
    strays = []
    for name in SITEMAPS:
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", open(path, encoding="utf-8").read()):
            if not u.startswith(SITE):
                continue
            rel = u[len(SITE) + 1:] or "index.html"
            if rel.endswith("/"):
                rel += "index.html"
            # a sitemap URL is written the way the site serves it: /blog/price, not
            # /blog/price.html. Both forms point at the same file, so both count.
            if os.path.splitext(rel)[1]:
                candidates = [rel]
            else:
                candidates = [rel + ".html", rel + "/index.html", rel]
            if not any(os.path.exists(os.path.join(ROOT, c)) for c in candidates):
                strays.append(u)
    if strays:
        for name in drop_locs(strays):
            print("sitemap: %s also advertised %d page(s) that are not in the tree"
                  % (name, len(strays)))

    print("%d page(s) on hold: %d kept as published, %d left out" % (len(held), len(restored),
                                                                    len(removed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
