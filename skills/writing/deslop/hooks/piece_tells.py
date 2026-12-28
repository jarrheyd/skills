"""Tells that only count in a piece other people read: a Doc or deck as doc_audit.py reads it live (the valley's
driveslop.mjs runs that at every door to his To review, so a new deck a script pushed is read there), the text of a
batchUpdate push in Bash, and a Docs tool call the copy hook reads as a doc send. A Drive connector upload goes
through artifact_slop_hook.py and skips this; doc_audit.py catches it at the To review door.
Chat sends, emails, tickets, file writes and deslop_check.py skip these: his own chat sends write dates as 11-19,
and our notes and briefs (25 of the last 80 files run through deslop_check.py) are full of them.

His notes on To review items, week of 12-18 (job Jmy1vcn5e015c, the valley's slop-notes check):
  12-24, on the valley revamp deck: "Mm-dd and 'now, thent he target' are one of the quick things on the first
    few slides i can catch as ai tell without reading the content yet"
Real question: does a reader-facing piece write a date the way our logs do (12-24) instead of the way a person
does (Dec 24)? House rule only.
Also here, for every install: a line that leans on a past meeting the reader never saw (check_provenance_dates below).
Not here: an eyebrow line in a doc's plain text (his 12-21 note on a client proposal). Tried on the last 20 Slides
and Docs that reached To review, it held SOW section headings in caps ("SCOPE OF WORK") and a table's header
cells, so without the doc's styles it cannot tell an eyebrow from a heading. The design hook keeps it in HTML.
"""
import os
import re

from shape_tells import check_deck_captions

# 12-24, 11-19: two-digit month and a day past 12, not part of an ISO date, a phone number or a longer run of digits.
# A day of 12 or under is left alone: "10-12" is as often a count range, a time slot or an age band as a date.
_MMDD = r"(?<![\d/.:-])(?:0[1-9]|1[0-2])-(?:1[3-9]|2\d|3[01])(?![\d/-]|[.:]\d)"
# Even past 12 the shape can be a count ("on 10-15 Key Accounts", "by 10-20 in Q1"), so only a date's own company
# counts: a cue word before the pair with the sentence or line ending after it, or a word that goes on after a date
# ("lands 12-24, then the review", "lands 12-24 then ..."; not "to", "and" or "or": "on 10-15 or more accounts"); a clock time with minutes right after it, our log stamp
# ("12-23 10:23pm"; "Ages 10-14 at 4pm" and "09-13, 12:30pm lunch" pass); or his/our before it and a note word after ("his 12-23 10:23pm words"). "from", "by", "until"
# and "live" are no cues: "from 10-12" and "open until 10-18" are hours, "grow by 10-15" a count.
_CUE = r"(?:on|since|through|before|after|due|dated|as of|week of|starting|ending|ends|starts|lands?|ships?|shipped|landed|moved|opened|closed|sent|signed|launch(?:es|ed)?)"
_ENDS = r"(?=[ \t]*(?:$|[.,;:!?)\]])|[ \t]+(?-i:then|so|but|when|while|we|they|it|i|you)\b)"
_CLOCK = r"\d{1,2}:\d\d[ \t]?(?:am|pm)\b"
PIECE_DATE = re.compile(
    r"(?im)\b" + _CUE + r"[ \t]+(?:the[ \t]+)?" + _MMDD + _ENDS
    + r"|" + _MMDD + r"[ \t]+" + _CLOCK
    + r"|\b(?:his|her|their|your|our|my)[ \t]+" + _MMDD + r"(?:[ \t]+\d{1,2}(?::\d\d)?[ \t]?(?:am|pm))?[ \t]+(?:note|notes|words|ask|call|meeting|sync|message|email|answer|send|review|deck|plan|draft)\b"
)


def _house():
    # mm-dd is a normal US date: this is one author's taste, so it runs only with house rules on (house.py), read
    # at call time so a test can switch it
    data = os.path.expanduser(os.environ.get("DESLOP_DATA", "~/.claude/deslop-data"))
    return os.environ.get("DESLOP_HOUSE") == "1" or os.path.exists(os.path.join(data, "house-rules.md"))


# 12-21 keeper, the 5th note on it (a client proposal): "referencing sources, specific dates, etc for a specific document
#   is such an AI slop ... If i was the president and i see 'based on what we shared last oct 23' like what is that".
# Real question: does the piece lean on a past meeting or deck the outside reader never saw, instead of standing on its own?
# Here, not in shape_tells: a chat or email to someone who was in that meeting ("we agreed on Dec 3") is fine. Any reader
# sees this one, so it runs with house rules off too. A month counts only as a whole word, full or short, so "agreed on decision 2" passes.
_MON = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?"
# Past only: a schedule line in a SOW ("Final concepts presented on Jan 15", "following our Jan 15 workshop") is a plan,
# not a reference. So the verb needs a person opening the clause or "as" before it ("we shared ... on Oct 27", "as we
# discussed on Oct 23"), or "last" before the month; a dated meeting needs "since", "per" or "as discussed in" and an
# owner ("per our Oct 23 deck"). The gap between verb and date stops at a clause break or a word that starts a new step
# ("We shared both concepts and the final review is on Jan 15", "We agreed to launch on Jan 15" pass), and after "in" a month and
# number followed by a noun is a count ("We presented in March 3 concepts").
PROVENANCE_DATE = re.compile(
    r"(?im)(?:(?:^[ \t]*(?:[-*\u2022][ \t]+)?|(?<=[.!?;:,][ \t]))(?:(?:last (?:week|month)|earlier|then|previously|recently|(?:a|one|two|three) weeks? ago)[ \t,]+)?(?:we|i|you|they)(?:'ve|\s+(?:also|already|have|had))?|\bas(?:\s+(?:we|i|you|they))?)\s+(?:shared|presented|showed|sent|discussed|agreed|aligned|walked [\w ]{1,20} through)\b(?:(?!\b(?:and|but|is|are|will|before|after|so|then|until|when|(?:to|for)\s+(?!(?:the|your|our|you|them|us|him|her|their|its|a|an|all|both)\b)[a-z]+|lands?|ships?|due|starts?|begins?|goes)\b)[^.,;\n]){0,60}?(?:\bon\s+" + _MON + r"\s+\d{1,2}(?:st|nd|rd|th)?\b|\bin\s+" + _MON + r"\s+\d{1,2}(?:st|nd|rd|th)?\b(?![ \t]+(?!(?:and|with|to|for|but|so|when)\b)[a-z]))"
    r"|\b(?:shared|presented|showed|sent|discussed|agreed|aligned)\b[^.\n]{0,60}?\blast\s+" + _MON + r"\s+\d{1,2}(?:st|nd|rd|th)?\b"
    r"|\bbased on what we (?:shared|discussed|presented|showed|agreed)\b"
    r"|\b(?:since|per|as\s+(?:shared|presented|discussed|agreed|aligned)\s+(?:in|at|on|during))\s+(?:our|your)\s+" + _MON + r"\s+\d{1,2}(?:st|nd|rd|th)?\s+(?:concept|deck|call|meeting|sync|direction|presentation|workshop)\b")


def check_provenance_dates(text):
    return [(text[:m.start()].count("\n") + 1, f"[BLOCK] leans on a past meeting or date the reader never saw ('{m.group(0).strip()[:60]}') - say the thing itself so the piece stands on its own")
            for m in PROVENANCE_DATE.finditer(text)]


def check_piece_tells(text):
    """BLOCK: lines leaning on a past meeting and deck captions like "Intro 1 of 3" (any reader), and log-style mm-dd dates (house rule), in a piece others read."""
    out = check_provenance_dates(text) + check_deck_captions(text)
    if not _house():
        return out
    for m in PIECE_DATE.finditer(text):
        out.append((text[:m.start()].count("\n") + 1, f"[BLOCK] date written as our logs write it ('{m.group(0).strip()[:40]}') - a reader-facing piece says Dec 24, not 12-24"))
    return out
