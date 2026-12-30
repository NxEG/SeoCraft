#!/usr/bin/env python3
"""How many indexing requests sit inside the account's rolling 24-hour window.

Google's Request Indexing limit is not published and is not a per-calendar-day,
per-property count: it is a rolling 24-hour window on the Google account. Measured
on 27 Dec 2026: 11 requests inside the window went through, the next one was
refused with "تم تجاوز الحصة". So the stop line is set at 10, one short of the
measured edge.

Reads review/index_attempts.log. A line counts when it says result=ACCEPTED or
result=UNCLEAR (an unclear click may have been consumed). QUOTA_EXCEEDED,
ALREADY_REQUESTED, SKIPPED and NOT SUBMITTED do not count.

Each line carries the Cairo time of the click as t=HH:MM, or t<=HH:MM when the
time is a bound rather than an observed clock reading (the commit that recorded
it, or the moment a refusal proved the click had already happened). A line with
no time at all is treated as inside the window - the conservative direction, it
stops earlier, never later - and the report says how many such lines there are.

Usage:
    python3 tools/acct24h.py [--at 'YYYY-MM-DDTHH:MM'] [--log PATH]
Exit code 0 = under the line, 1 = at or over the line (do not press).
"""
import argparse
import datetime as dt
import os
import re
import sys

STOP_AT = 10
# `t<=HH:MM` is a bound and `t=HH:MM` is an observed clock reading. The first version of this
# pattern was `t<=?`, which is "t<" with an optional "=" - it matched the bound and never matched
# the observed form, so every canonical line in the ledger was invisible: on 30 Dec 2026 the log
# held eleven presses and this guard read six of them.
LINE = re.compile(r'^(\d{4}-\d{2}-\d{2})(?:\s+t=(\d{2}:\d{2})|\s+t<=(\d{2}:\d{2}))?'
                  r'\s+(?:submitted|attempted)\s+(\S+)\s+result=(\w+)')
COUNTED = {'ACCEPTED', 'UNCLEAR'}


def add(url, result, at, note, log):
    """Append one press to the one ledger, in the one shape this file reads.

    Two ledgers is worse than none: on 30 Dec 2026 another agent pressed seven times between
    12:28 and 12:38 and the shared log had no row for any of them, so this guard reported six
    presses inside a window that actually held eleven. Whoever presses writes the row, in this
    shape, and this command is here so that writing it is one line rather than a format to
    remember.
    """
    when = dt.datetime.fromisoformat(at) if at else dt.datetime.now()
    line = "%s t=%s submitted %s result=%s" % (when.date().isoformat(), when.strftime("%H:%M"),
                                               url, result)
    if note:
        line += "  " + note
    with open(log, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print("logged: " + line)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--at', default=None, help="window end, local time 'YYYY-MM-DDTHH:MM'")
    ap.add_argument('--log', default=os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), 'review', 'index_attempts.log'))
    ap.add_argument('--add', metavar='URL', help='append one press to the ledger and exit')
    ap.add_argument('--result', default='ACCEPTED')
    ap.add_argument('--time', help="the press time, 'YYYY-MM-DDTHH:MM'")
    ap.add_argument('--note', default='')
    a = ap.parse_args()
    if a.add:
        return add(a.add, a.result, a.time, a.note, a.log)

    now = dt.datetime.fromisoformat(a.at) if a.at else dt.datetime.now().replace(second=0, microsecond=0)
    start = now - dt.timedelta(hours=24)

    inside, undated, all_counted, unparsed = [], [], 0, []
    with open(a.log, encoding='utf-8') as f:
        for raw in f:
            m = LINE.match(raw)
            if not m:
                # A line that says a submission happened but does not parse is the worst kind:
                # the counter reads zero and the window looks clean. On 29 Dec 2026 four
                # submissions were written as "2026-12-29 19:54 EET submitted ..." and the guard
                # counted none of them. Anything that mentions a submission and does not parse is
                # counted as undated - inside the window - and named.
                # A press line starts with a date and carries a URL. A note that merely mentions
                # a submission - "nothing was submitted", a trap recorded for the next agent - is
                # prose, and counting it inflated the window to thirteen on 30 Dec 2026 when the
                # ledger held eleven presses.
                if (re.match(r'^\d{4}-\d{2}-\d{2}', raw) and 'http' in raw
                        and re.search(r'\bsubmitted\b', raw)
                        and not re.search(r'result=(?:QUOTA_EXCEEDED|ALREADY_REQUESTED|SKIPPED|NOT SUBMITTED)', raw)):
                    unparsed.append((raw.strip()[:120],
                                     dt.date.fromisoformat(raw[:10]) >= start.date()))
                continue
            if m.group(5) not in COUNTED:
                continue
            all_counted += 1
            day, hhmm = m.group(1), m.group(2) or m.group(3)
            url = m.group(4)
            if hhmm is None:
                # conservative: no time on the line means it may be inside the window
                if dt.date.fromisoformat(day) >= start.date():
                    inside.append((day, '--:--', url, m.group(5)))
                    undated.append(url)
                continue
            when = dt.datetime.fromisoformat(f'{day}T{hhmm}')
            if when > now:
                continue  # replaying an earlier moment: this click had not happened yet
            if when >= start:
                inside.append((day, hhmm, url, m.group(5)))

    # Count the lines that would not parse before printing anything: a submission the log
    # records in a shape this parser does not know is a click the window must still hold.
    for u, in_window in unparsed:
        if in_window:
            inside.append(('?', '--:--', u, 'UNPARSED'))

    print(f'window: {start:%Y-%m-%d %H:%M} .. {now:%Y-%m-%d %H:%M} (24h)')
    n_unparsed_in = sum(1 for row in inside if row[3] == 'UNPARSED')
    print(f'inside: {len(inside)}  (stop at {STOP_AT}; {n_unparsed_in} of them unparsed lines)')
    for day, hhmm, url, res in sorted(inside):
        print(f'  {day} {hhmm}  {res:10s} {url}')
    if undated:
        print(f'lines with no time on them, counted as inside: {len(undated)} '
              f'(dated {start:%Y-%m-%d} or later)')
    print(f'counted lines in the whole log: {all_counted}')
    if unparsed:
        n_in = sum(1 for _, w in unparsed if w)
        print(f'UNPARSED submission line(s): {len(unparsed)} - {n_in} counted inside the window '
              f'(dated {start:%Y-%m-%d} or later), {len(unparsed) - n_in} older and NOT counted:')
        for u, w in unparsed:
            print(('  [inside] ' if w else '  [older]  ') + u)
    print('verdict: ' + ('STOP - do not press; the window must free up first'
                         if len(inside) >= STOP_AT else 'OK - a press fits'))
    return 1 if len(inside) >= STOP_AT else 0


if __name__ == '__main__':
    sys.exit(main())
