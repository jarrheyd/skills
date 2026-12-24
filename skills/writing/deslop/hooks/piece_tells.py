"""Tells that only count in a piece other people read: a Doc or deck as doc_audit.py reads it live (the valley's
driveslop.mjs runs that at every door to his To review), a Bash push to Docs or Slides, and a Docs connector write.
Chat sends, emails, tickets, file writes and deslop_check.py skip these: his own chat sends write dates as 11-19,
and our notes and briefs (25 of the last 80 files run through deslop_check.py) are full of them.

His notes on To review items, week of 12-18 (job Jmy1vcn5e015c, the valley's slop-notes check):
  12-24, on the valley revamp deck: "Mm-dd and 'now, thent he target' are one of the quick things on the first
    few slides i can catch as ai tell without reading the content yet"
Real question: does a reader-facing piece write a date the way our logs do (12-24) instead of the way a person
does (Dec 24)?
Not here: an eyebrow line in a doc's plain text (his 12-21 note on a client proposal). Tried on the last 20 Slides
and Docs that reached To review, it held SOW section headings in caps ("SCOPE OF WORK") and a table's header
cells, so without the doc's styles it cannot tell an eyebrow from a heading. The design hook keeps it in HTML.
"""
import re

# 12-24, 01-03: two-digit month and day, not part of an ISO date, a phone number or a longer run of digits.
_MMDD = r"(?<![\d/.:-])(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])(?![\d/-]|[.:]\d)"
# A count range ("10-12 people", "05-10 minutes") shares the shape, so only a date's own company counts:
# a word that comes before a date ("from" left out: "from 10-12" is a time slot), a clock time after it, a log line that opens on it, or it alone in brackets.
_CUE = r"(?:on|by|since|until|till|through|before|after|due|dated|as of|week of|starting|ending|ends|starts|lands?|ships?|shipped|landed|moved|opened|closed|sent|signed|launch(?:es|ed)?|live)"
# after a cue word, a unit or a clock word after the pair makes it a count or a time slot ("after 10-12 weeks")
_UNIT = r"(?!\s*(?:%|percent|people|persons|pax|weeks?|days?|months?|years?|yrs?|minutes?|mins?|hours?|hrs?|slots?|seats?|am|pm|o'?clock)(?![a-z]))"
PIECE_DATE = re.compile(
    r"(?im)\b" + _CUE + r"\s+(?:the\s+)?" + _MMDD + _UNIT
    + r"|" + _MMDD + r",?\s+(?:at\s+)?\d{1,2}(?::\d\d)?\s?(?:am|pm)\b"
    + r"|^[ \t#*>|-]*" + _MMDD + r"\s*[:)]\s"
    + r"|(?<!age )(?<!ages )(?<!aged )(?<!grade )(?<!grades )[(\[]" + _MMDD + r"[)\]]"
    + r"|\b(?:his|her|their|your|our|my)\s+" + _MMDD + r"\s+(?:note|notes|words|ask|call|meeting|sync|message|email|answer|send|review|deck|plan|draft)\b"
)


def check_piece_tells(text):
    """BLOCK: log-style mm-dd dates in a piece other people read."""
    out = []
    for m in PIECE_DATE.finditer(text):
        out.append((text[:m.start()].count("\n") + 1, f"[BLOCK] date written as our logs write it ('{m.group(0).strip()[:40]}') - a reader-facing piece says Dec 24, not 12-24"))
    return out
