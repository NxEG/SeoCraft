# Internal links per page — yes999-coupons and qannas-aljadeed, 27 Dec 2026

Method: read each site's live `sitemap.xml`, fetch every listed URL with curl (200 only), parse
every `<a href>` in the raw HTML, resolve it to an absolute URL, keep only links inside the site's
own path, drop self-links, and count **distinct source pages** per target. Counts are per source
page, so a page that links the same target five times counts once.

Two numbers are reported for each site:

- **plain** — every internal link counts, including the site-wide header, footer and homepage list.
- **strict** — the site's one "hub" page is removed (a page that links more than half of the site:
  the blog index on yes999, the homepage on qannas). This measures a link a reader or a crawler
  reaches *because of that page*, not because of the template.

## yes999-coupons — 215 pages in the sitemap, 215 fetched, 0 errors

| measure | pages with < 2 inlinks | of which 0 | median inlinks |
|---|---|---|---|
| plain | 1 | 0 | 9 |
| strict (blog index removed) | 2 | 1 | 8 |

The two pages below 2:

- `blog/noon-credits-expiry/` — **0 inlinks**: nothing on the site links to it, and the blog index
  does not list it.
- `blog/noon-gift-card-how-to-use/` — 1 inlink.

The site is otherwise well linked: median 9 inlinks, the homepage receives 214 and the blog index 191.

## qannas-aljadeed — 164 pages in the sitemap, 164 fetched, 0 errors

| measure | pages with < 2 inlinks | of which 0 | median inlinks |
|---|---|---|---|
| plain | 0 | 0 | 4 |
| strict (homepage removed) | **78 (47.6%)** | 0 | 3 |

Every item page gets exactly one link from the homepage list and nothing else; 78 of 164 pages get
**exactly one** content link. Their only other inbound link is the site template. Item pages have no
related-items block and no archive or category page that links them.

This is the difference that matters for crawling: on qannas, nearly half the site hangs off one list.
