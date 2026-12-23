# Review before publish, for price pages and package comparisons

A price article or a package comparison does not go live until an independent reviewer has
passed it. The reviewer is not part of the team that writes or publishes the page; the
person publishing stops and waits for the verdict instead of publishing and catching up
afterwards.

## Scope

SeoCraft only. YES999 has its own gate with a narrower trigger: an article claiming the
price of a named product at a named store, because there a number is checked once and left
alone. Coupon codes and store policies on YES999 are out of scope by decision (23 Dec 2026)
and carry the rule that covers them instead: every price, shipping threshold or refund
period states its source and the date it was read in the same paragraph.

## Why this exists

On 23 Dec 2026 the Semrush pricing article published with a package size that the page
itself contradicted, and a sentence saying the page does not publish. The price guard
(`scripts/check_prices.py`) checks that declared prices are visible and that the two do not
drift apart. It never reads the prose. The claim that misled a reader was in the prose, and
it was the independent reviewer who found it, after publication. A correction afterwards is
not a gate.

## How it works

`scripts/check_review_gate.py` runs in `stamp-sitemap-lastmod` after the sitemap check:

1. It looks at every page whose visible text changed in this run, compared against the
   commit the branch was on before the run (`github.event.before`, the same reference the
   sitemap guard uses).
2. A page counts as a price page or a package comparison when its text carries two or more
   currency amounts, or prices next to package tiers, or a package comparison.
3. For such a page it hashes the visible text and looks for a `pass` entry for exactly that
   hash in `review/approved.json`.
4. No entry: the run fails, and the failure prints the hash to record.

Any later edit changes the hash, so an approval covers the text that was reviewed and
nothing else. A date bump does not change the hash, because a date is not text.

## Recording a verdict

After the verdict arrives, and only then:

```
python3 scripts/check_review_gate.py --hash blog/semrush-pricing.html
```

Copy the hash into `review/approved.json` under the page path, with the reviewer, the date,
and the message the verdict arrived in. `verdict` must be `pass` for the gate to accept it;
a `fail` entry is kept as a record and does not open the gate.

```json
{
  "pages": {
    "blog/semrush-pricing.html": [
      {
        "reviewer": "independent-reviewer",
        "verdict": "pass",
        "reviewed_at": "2026-12-23",
        "evidence_message_id": "agentmsg-...",
        "content_sha256": "..."
      }
    ]
  }
}
```

## What this cannot see

Whether the reviewer really gave that verdict, and nothing in a file can. The chain is the
point: the verdict goes to the person who asked for the review, and comes back to the person
publishing from there. An entry written from your own judgement about your own work is not a
review, even when the work is good.

Whether the reviewer really gave that verdict. The gate proves an entry exists and matches
the text about to publish, and the entry names the reviewer and the message so a person can
check it. Nothing in a file can prove authorship, which is why the person publishing writes
the entry only after the verdict arrives, and why the message id is required.

Pages that carry no prices and no package comparison are outside this gate entirely, and
`tests/review_gate_cases.py` proves both directions: four cases that must fail and two that
must pass.
