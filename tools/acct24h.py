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
LINE = re.compile(r'^(\d{4}-\d{2}-\d{2})(?:\s+t<=?(\d{2}:\d{2}))?\s+(?:submitted|attempted)\s+(\S+)\s+result=(\w+)')
COUNTED = {'ACCEPTED', 'UNCLEAR'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--at', default=None, help="window end, local time 'YYYY-MM-DDTHH:MM'")
    ap.add_argument('--log', default=os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), 'review', 'index_attempts.log'))
    a = ap.parse_args()

    now = dt.datetime.fromisoformat(a.at) if a.at else dt.datetime.now().replace(second=0, microsecond=0)
    start = now - dt.timedelta(hours=24)

    inside, undated, all_counted = [], [], 0
    with open(a.log, encoding='utf-8') as f:
        for raw in f:
            m = LINE.match(raw)
            if not m or m.group(4) not in COUNTED:
                continue
            all_counted += 1
            day, hhmm = m.group(1), m.group(2)
            url = m.group(3)
            if hhmm is None:
                # conservative: no time on the line means it may be inside the window
                if dt.date.fromisoformat(day) >= start.date():
                    inside.append((day, '--:--', url, m.group(4)))
                    undated.append(url)
                continue
            when = dt.datetime.fromisoformat(f'{day}T{hhmm}')
            if when > now:
                continue  # replaying an earlier moment: this click had not happened yet
            if when >= start:
                inside.append((day, hhmm, url, m.group(4)))

    print(f'window: {start:%Y-%m-%d %H:%M} .. {now:%Y-%m-%d %H:%M} (24h)')
    print(f'inside: {len(inside)}  (stop at {STOP_AT})')
    for day, hhmm, url, res in sorted(inside):
        print(f'  {day} {hhmm}  {res:10s} {url}')
    if undated:
        print(f'lines with no time on them, counted as inside: {len(undated)}')
    print(f'counted lines in the whole log: {all_counted}')
    print('verdict: ' + ('STOP - do not press; the window must free up first'
                         if len(inside) >= STOP_AT else 'OK - a press fits'))
    return 1 if len(inside) >= STOP_AT else 0


if __name__ == '__main__':
    sys.exit(main())
