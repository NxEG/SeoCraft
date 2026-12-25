# review/index_attempts.log

Every Search Console indexing request, one line each: what was submitted, what Google
answered, and the running quota for the day. It lives here because scratch storage was
wiped once on 25 Dec 2026 and the log was lost; it was rebuilt from the session record
with a note saying so.

Rules this file records rather than decides (the user's, 22 and 25 Dec 2026):
- the quota belongs to one agent alone;
- one **successful** attempt per URL - a server error is not consumption, so it is retried;
- 9 per 24h is the logged ceiling.

Read it, do not tidy it. Each line is what happened at the time.
