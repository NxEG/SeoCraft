# Checks that stand between a commit and the live site

## Recording an independent review (review/approved.json)

A price page or a package comparison publishes only after an independent reviewer passed exactly that text. Two hashes are involved, and they are not the same thing:

- **blob_sha256** — the bytes of the committed file: `git show HEAD:<path> | sha256sum`. This is what the reviewer reads, and what the entry must be traceable to.
- **content_sha256** — the hash the gate checks: sha256 of the page's visible text after head, header, nav, footer and `dateModified` are stripped. `python3 scripts/check_review_gate.py --hash <path>` prints it, and the gate prints it too when it fails.

Record both. The entry needs `content_sha256`, `verdict: "pass"`, `reviewer`, `evidence_message_id` (the message the verdict arrived in) and `reviewed_at`. Any later edit to the page changes both hashes and needs a new review, so record them from the committed tree, never from a local build before the commit.

Getting this wrong once already cost a review round: the gate hash was sent to the reviewer, the reviewer had the blob hash, and the two could never match. Send both, side by side.
