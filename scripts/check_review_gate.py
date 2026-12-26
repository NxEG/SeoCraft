#!/usr/bin/env python3
"""Hold the pages under review, publish everything else.

The review gate used to judge the whole commit: one page without an approved review stopped
the deploy, so the approved pages in the same commit did not publish either. On 24 Dec 2026
that cost an hour and pushed the writer into reverting a page by hand and parking the
approved one on a side branch - a workaround that gets forgotten.

Now the gate decides per page:

  * a changed price page with an approved review publishes and leaves review/hold.txt;
  * a changed price page without one goes into review/hold.txt, and the deploy carries on;
  * scripts/apply_hold.py then restores every held page from the commit being deployed over,
    so the site keeps serving its published version, and a held page that is new in this
    commit is left out of the artifact rather than served.

The gate can still be run strict (--strict) for a local check, and that is what the tests
use to prove the failure path still exists.

Run: python3 scripts/check_review_gate.py --hold     (what the workflow runs)
     python3 scripts/check_review_gate.py --strict   (local: fail on anything unreviewed)
     python3 scripts/check_review_gate.py --hash PAGE...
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
HOLD = os.path.join(ROOT, "review", "hold.txt")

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
    """The file as the branch had it before this run, or None when it did not have it."""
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


RELATED = re.compile(r"مقالات\s+ذات\s+صلة|مقالات\s+مشابهة|اقرأ\s+أيض[ًا]?|"
                     r"related\s+articles|id=[\"']related|class=[\"'][^\"']*related", re.I)


LISTING_LINKS = 12
LISTING_LINKS_PER_1000_WORDS = 30


def article_html(html):
    """The article itself as markup: from its <h1> to the related-articles card."""
    html = re.sub(r"<script[^>]*application/ld\+json[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<head[^>]*>.*?</head>", " ", html, flags=re.S | re.I)
    for tag in ("header", "nav", "footer"):
        html = re.sub(r"<%s[^>]*>.*?</%s>" % (tag, tag), " ", html, flags=re.S | re.I)
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    start = re.search(r"<h1[^>]*>", html, re.I)
    if start:
        html = html[start.start():]
    stop = RELATED.search(html)
    if stop:
        html = html[:stop.start()]
    return html


def is_listing(html):
    """A page that is a list of links to other pages, not an article.

    blog.html is the index: on 24 Dec 2026 a new article card in it made the page look like
    a changed price page and it was held, so the card did not publish. A card is not content
    the gate has any business reviewing, and a listing page is nothing but cards.
    """
    body = article_html(html)
    links = len(re.findall(r"<a\s[^>]*href=", body, re.I))
    if links < LISTING_LINKS:
        return False
    # links per 1000 words, so a long article that happens to carry many inline links is
    # still an article: blog.html is 95 links in 1069 words (89 per 1000), an article with
    # twelve links in two thousand words is 6
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    density = links * 1000.0 / max(words, 1)
    return density >= LISTING_LINKS_PER_1000_WORDS


def article_body(html):
    """The article itself: from its <h1> to the last section before the related-articles card.

    A card changing is not the article changing. On 24 Dec 2026 ten pages had their
    dateModified moved because a related-articles card changed, and a gate that judges the
    whole page would hold those pages for review too. Both the gate and the hold use this
    one definition, so a card can never cause a hold, a review or a date change.
    """
    html = re.sub(r"<script[^>]*application/ld\+json[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<head[^>]*>.*?</head>", " ", html, flags=re.S | re.I)
    for tag in ("header", "nav", "footer"):
        html = re.sub(r"<%s[^>]*>.*?</%s>" % (tag, tag), " ", html, flags=re.S | re.I)
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    start = re.search(r"<h1[^>]*>", html, re.I)
    if start:
        html = html[start.start():]
    else:
        # a page with no h1 has no article boundary to find: judge the whole stripped body
        # rather than nothing, or a real change would read as untouched
        pass
    # the body runs from the h1 to the related-articles card, or to the end of the page when
    # there is no card: cutting at </article> instead would miss a change written after it,
    # which is still text a reader sees
    stop = RELATED.search(html)
    if stop:
        html = html[:stop.start()]
    text = re.sub(r"<[^>]+>", " ", html)
    text = htmllib.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r'"dateModified"\s*:\s*"[0-9-]{10}"', "", text)


VOLATILE = ("dateModified", "datePublished", "dateCreated")


def normalized_schema(html):
    """Every JSON-LD block on the page, stable and without the dates.

    The gate used to hash only the visible text, and article_text drops <script> blocks, so a
    price could be changed inside the structured data and the hash would not move. On 24 Dec
    2026 an Offer with 900 and 150 riyals was added to seooffer.html that way and published
    with no review. The schema is part of what a search engine reads, so it is part of the
    text the reviewer approves. The dates are left out because they move on their own.
    """
    out = []
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html,
                            re.S | re.I):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            out.append(re.sub(r"\s+", " ", block).strip())
            continue

        def clean(x):
            if isinstance(x, dict):
                return {k: clean(v) for k, v in sorted(x.items()) if k not in VOLATILE}
            if isinstance(x, list):
                return [clean(v) for v in x]
            return x

        out.append(json.dumps(clean(data), ensure_ascii=False, sort_keys=True))
    return "\n".join(sorted(out))


def normalized_scripts(html):
    """Inline scripts, in a stable order.

    Why they are in the payload: on 25 Dec 2026 an inline script on blog.html started
    counting the cards and writing the number into the page, and the hash did not move -
    the visible HTML had not changed, the text appeared through JS. A page whose reader
    sees a different number is a different page, so the script that writes it is part of
    what the reviewer approves.
    """
    out = []
    for m in re.finditer(r'<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>', html, re.S | re.I):
        attrs, body = m.group(1), m.group(2)
        if re.search(r'application/ld\+json', attrs, re.I):
            continue
        out.append(json.dumps(re.sub(r"\s+", " ", body).strip(), ensure_ascii=False))
    return "\n".join(sorted(out))


def head_payload(html):
    """The document head: title, description, canonical, social cards.

    Why it is in the payload: on 26 Dec 2026 the reviewer found that page_payload was
    article_body + schema + scripts, and article_body cuts from <h1>, so <head> was outside
    the hash. The meta description could say the opposite of the corrected body and the
    hash would not move - and the meta description is the snippet a search engine shows.
    The JSON-LD blocks are left out here because normalized_schema already covers them.
    """
    m = re.search(r"<head[^>]*>(.*?)</head>", html, re.S | re.I)
    if not m:
        return ""
    head = m.group(1)
    head = re.sub(r"<script[^>]*application/ld\+json[^>]*>.*?</script>", " ", head,
                  flags=re.S | re.I)
    head = re.sub(r"\s+", " ", head).strip()
    return re.sub(r'"date(Modified|Published|Created)"\s*:\s*"[0-9-]{10}"', "", head)


def legacy_payload(html):
    """The payload as it was before 26 Dec 2026, when <head> was still outside the hash.

    Kept only so an approval recorded under the old definition can still be recognised as an
    approval of that exact text. It is never used to judge a new change.
    """
    return (article_body(html) + "\n---schema---\n" + normalized_schema(html)
            + "\n---scripts---\n" + normalized_scripts(html))


def page_payload(html):
    """What the reviewer is approving: the article, the head, the schema, the scripts."""
    return (article_body(html) + "\n---head---\n" + head_payload(html)
            + "\n---schema---\n" + normalized_schema(html)
            + "\n---scripts---\n" + normalized_scripts(html))


SCHEMA_PRICE = re.compile(r'"price"\s*:\s*"?([0-9][0-9.,]*)"?')


def schema_prices(html):
    """Every price the structured data claims, as floats."""
    out = []
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html,
                            re.S | re.I):
        for m in SCHEMA_PRICE.finditer(block):
            try:
                out.append(float(m.group(1).replace(",", "")))
            except ValueError:
                pass
    return out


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


def load_hold():
    """Paths on hold, in the order the file lists them. Comments and blanks are dropped."""
    if not os.path.exists(HOLD):
        return []
    out = []
    with open(HOLD, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if line and line not in out:
                out.append(line)
    return out


def save_hold(paths, original_lines=None):
    """Rewrite hold.txt, keeping the header comment the file already carries."""
    if original_lines is None:
        original_lines = []
        if os.path.exists(HOLD):
            original_lines = [l.rstrip("\n") for l in open(HOLD, encoding="utf-8")]
    header = []
    body = []
    for line in original_lines:
        if line.lstrip().startswith("#") and not body:
            header.append(line)
        elif line.strip() and not line.lstrip().startswith("#"):
            body.append(line.strip())
    if not header:
        header = ["# Pages held from publishing, one repo-relative path per line."]
    # one line per page: a page already in the file can also be appended by this run, and a
    # duplicated line reads like two pages are held when only one is
    paths = list(dict.fromkeys(paths))
    text = "\n".join(header) + "\n" + "".join(p + "\n" for p in paths)
    if os.path.exists(HOLD) and open(HOLD, encoding="utf-8").read() == text:
        return False
    os.makedirs(os.path.dirname(HOLD), exist_ok=True)
    with open(HOLD, "w", encoding="utf-8") as f:
        f.write(text)
    return True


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
    ap.add_argument("--strict", action="store_true",
                    help="fail on any unreviewed price page (the default)")
    ap.add_argument("--hold", action="store_true",
                    help="hold unreviewed pages and let the rest publish (what the workflow runs)")
    ap.add_argument("--hash", nargs="*", metavar="PAGE",
                    help="print the content hash of these pages (or every qualifying page) and exit")
    args = ap.parse_args()

    if args.hash is not None:
        targets = [os.path.join(ROOT, p) for p in args.hash] or pages()
        for p in targets:
            if not os.path.exists(p):
                print("missing:", p)
                continue
            raw = open(p, encoding="utf-8").read()
            text = article_body(raw)
            ok, why = qualifies(text)
            print("%s  %s%s" % (content_hash(page_payload(raw)), rel_path(p),
                                "  [%s]" % why if ok else ""))
        return 0

    base = args.base or _base_ref()
    label = base or "origin/main"
    print("comparing against %s" % label)
    manifest = load_manifest()
    held = load_hold()
    # a hold already committed is a decision someone made; a hold written by an earlier run
    # of this gate in the same working tree is not, or a second run would quietly pass a page
    # that was never reviewed
    base_hold = set()
    raw = _reference_blob("review/hold.txt", base)
    if raw:
        for line in raw.splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                base_hold.add(line)
    needs, approved, already_held, released, seen, listings = [], [], [], [], 0, []
    schema_bad = []
    for p in pages():
        rel = rel_path(p)
        raw_html = open(p, encoding="utf-8").read()
        if is_listing(raw_html):
            listings.append(rel)
            continue
        text = article_body(raw_html)
        ok, why = qualifies(text)
        if not ok:
            continue
        payload = page_payload(raw_html)
        prev = _reference_blob(rel, base)
        if prev is not None and page_payload(prev) == payload and rel not in held:
            continue                      # untouched in this run: not this gate's business
        # a page already on hold is always judged, even when it did not change in this run:
        # the approval that clears it can land in a later commit, and a hold this gate never
        # looks at again is a hold nobody can clear
        seen += 1
        h = content_hash(payload)
        entry = next((e for e in manifest.get(rel, [])
                      if e.get("content_sha256") == h and e.get("verdict") == "pass"
                      and e.get("reviewer") and e.get("evidence_message_id")), None)
        mismatch = [pv for pv in schema_prices(raw_html)
                    if pv not in [float(x.replace(",", "")) for x in
                                  re.findall(r"([0-9][0-9.,]*)", text)]]
        if mismatch:
            print("FAIL: %s declares %s in its structured data and the page does not show it"
                  % (rel, mismatch))
            schema_bad.append((rel, mismatch))
        if entry:
            approved.append((rel, entry))
            if rel in held:
                held.remove(rel)
                released.append(rel)
            print("PASS %s - reviewed %s by %s" % (rel, entry.get("reviewed_at", "?"),
                                                   entry["reviewer"]))
        elif rel in base_hold:
            already_held.append(rel)
        else:
            needs.append((rel, h, why))
            held.append(rel)

    for rel, h, why in needs:
        print("HOLD %s changed and carries %s, no approved review for this text" % (rel, why))
        print("      it keeps its published version; record the verdict in review/approved.json")
        print("      with content_sha256 %s when the review passes" % h)
    # a page that is no longer judged - a listing now, or no prices any more - cannot stay
    # on hold: a hold that nobody can clear is how a page disappears from the site for good
    for rel in list(held):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        raw_html = open(path, encoding="utf-8").read()
        if is_listing(raw_html) or not qualifies(article_body(raw_html))[0]:
            held.remove(rel)
            released.append(rel)
            print("RELEASE %s is not a reviewed price page any more and leaves the hold" % rel)

    # a page that is no longer judged - a listing now, or no prices any more - cannot stay
    # on hold: a hold nobody can clear is how a page disappears from the site for good
    for rel in list(held):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        raw_html = open(path, encoding="utf-8").read()
        if is_listing(raw_html) or not qualifies(article_body(raw_html))[0]:
            held.remove(rel)
            if rel not in released:
                released.append(rel)
            print("RELEASE %s is not a reviewed price page any more and leaves the hold" % rel)

    for rel in already_held:
        # it is on hold AND its body changed in this run: the new text is not published, and
        # nobody would know unless this says so. The site keeps serving the old version, which
        # is right, but a hold is not a place for a change to sit unnoticed.
        print("STILL HELD %s: its article body changed in this run and the new text is NOT "
              "published. The site keeps serving the old version until a review passes." % rel)
    for rel in released:
        print("RELEASE %s is approved again and publishes" % rel)

    changed = save_hold(held)
    if changed:
        print("review/hold.txt updated: %d page(s) held" % len(held))
    print("%d price page(s) changed, %d approved, %d held"
          % (seen, len(approved), len(already_held) + len(needs)))

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary and (needs or already_held or released):
        try:
            with open(summary, "a", encoding="utf-8") as f:
                f.write("\n### review gate\n\n")
                for rel, h, why in needs:
                    f.write("- **held (new)** `%s` - %s, no approved review\n" % (rel, why))
                    f.write("- **still held** `%s` - body changed, new text not published\n" % rel)
                for rel in released:
                    f.write("- **released** `%s` - approved again, publishing\n" % rel)
        except OSError:
            pass

    if schema_bad:
        print("%d page(s) declare a price in structured data that the page does not show"
              % len(schema_bad))
        return 1

    if needs and not args.hold:
        # strict is the default: a person running this by hand wants to know that a page
        # would not publish. --hold is what the workflow runs, because one page under
        # review must not stop the rest of the site from publishing.
        print("strict: %d unreviewed price page(s) would not publish" % len(needs))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
