# Checks that stand between a commit and the live site

## Recording an independent review (review/approved.json)

A price page or a package comparison publishes only after an independent reviewer passed exactly that text. Two hashes are involved, and they are not the same thing:

- **blob_sha256** — the bytes of the committed file: `git show HEAD:<path> | sha256sum`. This is what the reviewer reads, and what the entry must be traceable to.
- **content_sha256** — the hash the gate checks: sha256 of the article text, the document `<head>` (title, description, og and twitter cards), the JSON-LD blocks and the inline scripts, with header, nav, footer and `dateModified` stripped. The head joined the payload on 26 Dec 2026: the meta description was outside the hash, so the snippet a search engine shows could say the opposite of the corrected body and nothing moved. `python3 scripts/check_review_gate.py --hash <path>` prints it, and the gate prints it too when it fails.

Record both. The entry needs `content_sha256`, `verdict: "pass"`, `reviewer`, `evidence_message_id` (the message the verdict arrived in) and `reviewed_at`. Any later edit to the page changes both hashes and needs a new review, so record them from the committed tree, never from a local build before the commit.

Getting this wrong once already cost a review round: the gate hash was sent to the reviewer, the reviewer had the blob hash, and the two could never match. Send both, side by side.

## The version a gate publishes is chosen from the approval log, never from the commit history

26 Dec 2026. `check_dates.py` refused a deploy, so that commit never reached the site. The next
deploy used it as its base, and `apply_hold.py` restored a held page from the base — so a page
whose byte was never signed became the live page. The content was right; the byte was not
approved and its `dateModified` was wrong.

Two rules came out of it:

- Any mechanism that chooses which version of a page goes live reads `review/approved.json`,
  not `git log`. `apply_hold.py` now walks the page's own history and takes the newest blob
  whose text matches a recorded approval, falling back to the base blob only when the page has
  no approval at all.
- A gate that refuses a deploy leaves the refused commit in the history. Before restoring a
  page, read the live page and state the actual difference. Rolling back is publishing too,
  and a rollback based on someone's description of the live site is a rollback based on
  nothing: on this date the live page already carried the corrected content, and the only
  real difference was one date field.

`check_dates.py` skips pages on review hold: the deploy serves their last approved version, so
the working tree's date is not the date a reader sees.
