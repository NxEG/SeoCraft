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

## qannas-aljadeed: the distribution, and what "fixed" has to look like

Counts below exclude the homepage, which links one list to everything and hides the real shape.

| inlinks | pages |
|---|---|
| 1 | 78 |
| 2 | 2 |
| 3 | 24 |
| 4 | 12 |
| 5 | 3 |
| 6 | 3 |
| 7 | 3 |
| 11 | 1 |

Baseline, 27 Dec 2026, 164 pages: **median 3 · pages under 2 = 78 (47.6%) · under 4 = 104 (63.4%) ·
under 6 = 119 (72.6%)**.

The 78 named pages are in `review/qannas-inlink-gaps.csv` with the date and topic taken from each
page's own path (18 of them carry no date in the path). By topic the largest groups are gold 17,
ai 15, games 4, medicine 3, dollar 3, med 3.

**Success criteria for the fix — set before the work starts, not after:**

- **0 pages under 4 inlinks** (homepage excluded). This is the bar.
- **median ≥ 6.**
- no page whose only inbound link is the homepage.

A related-items block of four sibling links per item page, where every page also appears in four
other pages' blocks, clears all three: the floor becomes 4 by construction, and the median moves
to the 6-8 range. Anything short of the floor is the same defect with better styling.

## After the related-items block shipped — same method, 27 Dec 2026, 10:49

Re-crawled the live site with the identical method (sitemap URLs, raw HTML, distinct source pages,
homepage excluded). 164 pages.

| measure | before | after |
|---|---|---|
| pages under 2 | 78 (47.6%) | **0** |
| pages under 4 | 104 (63.4%) | **0** |
| pages under 6 | 119 (72.6%) | **0** |
| median | 3 | **6** |
| minimum | 1 | **6** |

Distribution now: 6 inlinks on 135 pages, 7 on 1, 8 on 1, 24 on 3, 162 on 23, 163 on 1.

The success bar set before the work (0 under 4, median >= 6, no page hanging off the homepage
alone) is met on all three counts, measured by distinct source pages rather than by href count.

**One thing to watch:** 24 pages now carry about 162 inlinks each out of 164 pages — a link on
nearly every page of the site. That is a site-wide link rather than a related link. It is not a
defect, but it carries little weight and should be a deliberate choice, not a side effect of the
block repeating a category link in every instance.
