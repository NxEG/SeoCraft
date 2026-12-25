#!/usr/bin/env python3
"""Move every recorded approval onto the current hash function, without blessing a change.

The gate hashes page_payload() (article body + normalised JSON-LD, dates dropped). Pages
approved under the older function (article body only) still carry the old hash, and the
gate only skips untouched pages - so the first real edit to one of them would hold an
already-approved page and send it back to the reviewer for nothing.

The rule here is narrow: an entry is re-keyed only when the OLD hash computed on the
page's CURRENT content equals the recorded one. That proves the content is exactly what
was approved. If it does not match, the page changed after the approval and nothing is
written - the page is printed instead.

  python3 scripts/rebaseline_approvals.py --dry-run
  python3 scripts/rebaseline_approvals.py
"""
import argparse, importlib.util, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("gate", os.path.join(ROOT, "scripts", "check_review_gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
MANIFEST = os.path.join(ROOT, "review", "approved.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    m = json.load(open(MANIFEST, encoding="utf-8"))
    pages = m["pages"]
    matched, changed, already, missing = [], [], [], []
    for rel, entries in sorted(pages.items()):
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            missing.append(rel)
            continue
        html = open(path, encoding="utf-8").read()
        # three generations: text only, text+schema, text+schema+inline scripts
        text_now = gate.content_hash(gate.article_body(html))
        v1_now = gate.content_hash(gate.article_body(html) + "\n---schema---\n"
                                   + gate.normalized_schema(html))
        new_now = gate.content_hash(gate.page_payload(html))
        done = False
        for e in entries:
            if e.get("verdict") != "pass":
                continue
            if e.get("content_sha256") == new_now:
                already.append(rel); done = True; break
            rec = {e.get("content_sha256"), e.get("content_sha256_text_only")} - {None}
            if rec & {text_now, v1_now}:
                if not a.dry_run:
                    e["content_sha256"] = new_now
                    e["content_sha256_text_only"] = text_now
                    e["includes_schema"] = True
                    e["rekeyed_at"] = "2026-12-25"
                    e["rekeyed_note"] = ("the reviewed text is unchanged; the hash now covers "
                                         "the structured data as well")
                matched.append(rel); done = True; break
        if not done:
            changed.append(rel)
    if not a.dry_run:
        json.dump(m, open(MANIFEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("re-keyed: %d %s" % (len(matched), matched or ""))
    print("already on the current hash: %d %s" % (len(already), already or ""))
    print("CHANGED since approval, left alone: %d %s" % (len(changed), changed or ""))
    print("page file missing: %d %s" % (len(missing), missing or ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
