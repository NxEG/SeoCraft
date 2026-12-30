# SeoCraft build toolchain

- `secret_scan.sh` — pre-push secret scan for a public repo: credential patterns across every tracked file, plus the repo's own remote token searched in the tree and in all history. Run it before every push: `bash tools/secret_scan.sh $PWD`.
  **A green scan from a fresh clone is not proof that the token is absent from the tree or the history** — the value pass is skipped when the remote URL carries no token, and it says so loudly in the output. CI (`.github/workflows/secret-scan.yml`) puts the run's token in the remote URL so the pass runs, and runs `tests/secret_scan_cases.py` first so the guard is shown to fail before it is trusted to pass.
  Local hook, once per clone: `git config core.hooksPath .githooks`.
  **The scan reads itself:** a credential shape written into a comment, a test or this file is a
  hit, and a scanner that flags its own text is a scanner people switch off. Assemble fixtures at
  runtime, and describe a shape in words instead of writing an example of it.
- The article builder, the article bodies and the specs live outside the site repo in `build-seocraft/` (build.py, art_*.html, specs/*.json). Price articles carry a `price_check` file and the builder refuses to write the page unless every row passes the four checks.
