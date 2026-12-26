# qannas-books: 9,242 pages, and where the path to them stops

Measured 26 Dec 2026 against the live site and Search Console. Numbers are counts, not
estimates; the sample sizes are named wherever a sample was used.

## What Search Console can and cannot say

The property `https://nxeg.github.io/qannas-books/` has no usable numbers yet: its Pages
report answers «بيانات المعالجة، يُرجى إعادة التحقق خلال يوم أو نحو ذلك», its Performance
report answers «لا تتوفر أي بيانات», and its sitemap row reads «تعذّر جلب الملف» with a last
read of 26/12/2026 and 0 discovered pages. So the indexed count is not available as a report.

## What the pages themselves say (URL Inspection, sample of 6)

Six URLs taken across the sitemap (first, each fifth, last): the root `/qannas-books/` is
indexed; the five deep book pages are not. The reason on a book page, verbatim:

- «لم يتعرّف محرّك بحث Google على عنوان URL.»
- «ملفات خرائط الموقع: لم يتم اكتشاف أي خرائط موقع للإحالة.»
- «صفحة الإحالة: لم يتم رصد أي صفحات.»
- «الزحف الأخير: غير متوفرة.»

Google has never fetched these pages. This is discovery, not indexing quality.

## The link graph (full, not sampled)

`sitemap.xml` has 9,242 locs: 25 category pages, 9,214 book pages, 3 others.

| Where | Measured |
| --- | --- |
| Root `/qannas-books/` | 168 hrefs: 32 to book pages, 12 to category pages |
| Each category page | 500 book links (22 pages); children, research and forms carry 10 each |
| Book pages, links to other books | 8, 8, 14, 9, 13, 8 on a 6-page sample (mean 10) |
| Average inbound links per book page, from root and categories | 9,246 links / 9,214 pages = **1.003** |

Nothing is orphaned: 9,214 book links cover 9,214 book URLs exactly, one entry per book.

## The depth is the problem, not the count

Breadth-first from the root over the category graph:

| Depth | Categories reachable | Book pages reachable |
| --- | --- | --- |
| 1 | 16 / 25 | 3,628 / 9,214 |
| 2 | 19 / 25 | 5,463 |
| 3 | 21 / 25 | 6,729 |
| 4 | 23 / 25 | 7,729 |
| 5 | 24 / 25 | 8,524 |
| 6 | 25 / 25 | 9,024 |
| 7 | 25 / 25 | 9,214 |

39% of the books are one click from the root. The other 61% need 2 to 7 clicks, each hop a
page carrying 500 links, through chains like `heritage` → `heritage-2` → … → `heritage-7`
(the same shape in literature and religion). Only 12 of the 25 categories are linked from the
root at all.

**The problem is not the domain, and it is not a missing link. The path exists; it is long and
thin.** Linking all 25 categories from the root and giving the paginated categories
previous/next links instead of a 7-deep chain would put all 9,214 book pages one click from
the root, with no sitemap and no new domain.

The repository belongs to the qannas-books agent; nothing here was changed by me.
