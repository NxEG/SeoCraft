# SeoCraft build toolchain

- `secret_scan.sh` — pre-push secret scan for a public repo: credential patterns across every tracked file, plus the repo's own remote token searched in the tree and in all history. Run it before every push: `bash tools/secret_scan.sh $PWD`.
- The article builder, the article bodies and the specs live outside the site repo in `build-seocraft/` (build.py, art_*.html, specs/*.json). Price articles carry a `price_check` file and the builder refuses to write the page unless every row passes the four checks.
