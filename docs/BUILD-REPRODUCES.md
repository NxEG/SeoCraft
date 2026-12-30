# What still does not rebuild, measured 30 Dec 2026

`python3 scripts/check_build_reproduces.py` on `6ce170e`: **25 of 117 pages differ.**
Before that commit it was 38 of 117. The 13 that closed did so because the generator was
printing JSON-LD compactly while 33 committed pages carry it spaced, and because the index
date and the article-count drift script were missing from the generator.

The rule for the rest: **the generator must produce the bytes that are committed.** It may not
improve a page that has been reviewed. A page that cannot be reproduced is reported by name,
not generated into something else.

## The four causes, by page

1. **`dateModified` dropped by the generator (10 pages)**
   `about.html`, `faq.html`, `app-development/pwa.html`, `backlinks/link-audit.html`,
   `digital-marketing/google-ads.html`, `marketing-consulting/session.html`,
   `seo-services/audit.html`, `seo-services/ecommerce.html`,
   `social-media-management/content-production.html`, `web-development/landing-pages.html`.
   Each also gains the `author` footer link.

2. **The `author` footer link added to blog pages whose content also moved (8 pages)**
   `blog/seo-audit-guide.html`, `blog/seo-cost-saudi.html`, `blog/seo-packages-included.html`,
   `blog/service-page-copy.html`, `blog/social-media-strategy.html`,
   `blog/technical-seo-basics.html`, `blog/web-development-seo.html`, `blog/what-is-seo.html`.
   The footer link alone does not move the review payload; the read-time line ("9 دقائق" in
   the committed page, "8" from the generator) and the closing CTA paragraph do. Those are
   content changes, so each needs a review before it can be rebuilt.

3. **`packages.html`** — `dateModified` dropped, and the `seooffer` and `t-checkseo` footer
   links are dropped by the generator.

4. **Text differs (5 pages)** — `blog.html`, `case-studies.html`, `contact.html`,
   `privacy-policy.html`, `terms-of-use.html`.

## `blog.html` cannot be generated from `_build/` as it stands

The blog generator knows **22 articles**; the site has **67**. Regenerating `blog.html` would
delete 45 cards and rewrite the stated count. Until the generator loads every article, this
page stays hand-maintained and this guard keeps failing on it. That failure is the honest
state, not a bug to silence.

## Order of work

1. `dateModified` on every page type the generator writes (cause 1 and 3).
2. Footer links per page type: keep `seooffer` and `t-checkseo` on `packages.html`, and decide
   the `author` link once for all page types instead of adding it to some and not others.
3. The 45 articles that live outside `_build/blog_*.py`: either move them into the article data
   or teach the guard which pages are hand-maintained, and say which in the report.
4. Only then `blog.html`.
5. Acceptance: zero of 117 differ, and `check_review_gate --hold` holds no page.
