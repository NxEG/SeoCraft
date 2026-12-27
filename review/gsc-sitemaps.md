# Search Console sitemap rows — what the console says, 27 Dec 2026

Measured on the live console, not from memory.

## The `nxeg.github.io` host is crawled and its pages are indexed

URL inspection, property `https://nxeg.github.io/yes999-coupons/`, URL
`https://nxeg.github.io/yes999-coupons/`:

- «عنوان URL متوفّر على محرّك بحث Google» — the URL is on Google.
- «فهرسة الصفحات: تمت فهرسة الصفحة.»

The same property's overview reports **21 pages indexed, 0 not indexed**.

So the host is not blocked: Google fetches these pages and indexes them. Whatever is wrong
with the sitemap rows, it is not the host and it is not robots (`robots.txt` is `Allow: /`).

## Every sitemap row under this host reads «تعذّر جلب الملف» with an empty last-read date

Property `https://nxeg.github.io/yes999-coupons/`, 27 Dec:

| sitemap | submitted | last read | status | pages |
|---|---|---|---|---|
| `/sitemap.xml` | 26/12/2026 | *(empty)* | تعذّر جلب الملف | 0 |
| `/sitemap-hubs.xml` | 26/12/2026 | *(empty)* | تعذّر جلب الملف | 0 |

An empty «تاريخ آخر قراءة» means Google never read the file; 26/12 is the submission date, not
a read. The file itself is sound: 200, `application/xml`, 24360 bytes, 209 `<loc>`, all under the
property path, byte-identical when requested with the Googlebot user agent, `x-proxy-cache: MISS`,
`age: 0`.

## Dormant record waiting for a hand: `sitemap-external.xml`

Property `sc-domain:prayertimessaudi.com` still lists `https://prayertimessaudi.com/sitemap-external.xml`
(submitted 26/12/2026, last read empty, «تعذّر جلب الملف», 0 pages) although the file no longer
exists. The other four rows on that property are healthy: `cities.xml` 73 · `articles.xml` 83 ·
`ramadan-1448.xml` 28 · `sitemap.xml` 20.

Removing the row was attempted three ways on 27 Dec — the row's `⋮` button by ref, by screenshot
coordinates, and by the element's CSS-pixel centre — and no menu opened any of the three times.
The control is not reachable from the console UI as rendered for this account. It is a cosmetic
failed row and it changes nothing about indexing, so it stays logged here until someone removes it
by hand.
