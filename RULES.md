# Rules that guards enforce

Short, because each one exists because it was broken.

## Bidi isolation belongs in visible text only

Arabic body text that prints a numeric range (`50,000–99,999`) lays the two numbers out right to
left unless the range is isolated, so the reader sees the range reversed while the markup is
correct. The fix is `<bdi dir="ltr">50,000–99,999</bdi>` **in the rendered body**.

It must not appear:

- **inside `<script>` or `<style>`** - a JSON-LD block with markup in it stops parsing and the
  whole schema is lost (`Expecting ',' delimiter`, 29 Dec 2026);
- **inside an attribute value**, such as a meta description, where it is printed as text;
- **anywhere before `<body>`**, where everything is metadata.

`scripts/check_bidi_isolation.py` fails the build on any of the three and is wired into the
structured-data workflow. It also prints how many visible ranges are still unisolated, so the
remaining work is a number in the log rather than a surprise on a reader's screen.

## A date on a page says what it measures

`آخر تحديث` alone does not. `آخر تحديث للموقع` and `آخر تحقق من الأسعار` do. A date that comes
from the build rather than from a record is a claim, not a measurement.

## One question, one gate

Two guards answering the same question produce one red and one green on the same page, and the
work stops while people argue with the colour. When a rule already has a guard, the second one
is a duplicate to remove, not a second opinion.

## A credential never appears in output

A remote URL, a token, or a password is never printed in a report, a log, a commit message, or a
tool call whose output another agent reads. When a credential turns up somewhere it should not
be, name the file and the kind of secret, never the value: "the remote URL in `.git/config`
carries a GitHub token" is enough for anyone to act on, and printing the value turns a contained
problem into a burned one. Secrets live outside the repository tree, in a file the owner keeps
at mode 600, and reach git through a credential helper rather than through a URL.
