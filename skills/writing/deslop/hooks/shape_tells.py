"""Shape tells: sentence-pair rhythms that phrase lists miss (2026-10-29).

A reviewer flagged a draft and its deck: "this not that. that not this. phrase 1, phrase 2.
one person, several results." None of the four shapes below tripped the hook. They block in
files, in drafts and in chat sends. Each check is tuned against the writer's own sent
messages (his-sends-sample.txt must stay clean, flagged.txt must all block, both in
$DESLOP_DATA): run scripts/regress.py after any change.
"""

import re

from house import HOUSE

NEG = re.compile(r"(?i)\b(?:doesn'?t|don'?t|isn'?t|aren'?t|wasn'?t|won'?t|can'?t|not|never|no longer)\b")
PRONOUN_START = re.compile(r"(?i)^(?:it|they|this|that|he|she|we|it'?s|they'?re|what)\b")
STOP = {"that", "this", "with", "from", "they", "them", "their", "there", "what", "when", "have",
        "been", "were", "will", "would", "could", "should", "about", "into", "than", "then",
        "just", "only", "more", "also", "because", "each", "every", "some"}


def _sentences(text):
    out = []
    for line_no, line in enumerate(text.split("\n"), 1):
        for s in re.split(r"(?<=[.!?])\s+", line.strip()):
            s = s.strip()
            if s:
                out.append((line_no, s))
    return out


def _stems(s):
    out = set()
    for w in re.findall(r"[a-z]{3,}", s.lower()):
        if w in STOP or w in {"the", "and", "but", "for", "are", "was", "its", "not", "don", "doesn", "isn"}:
            continue
        out.add(re.sub(r"(?:ing|ed|es|s)$", "", w) if len(w) > 4 else w.rstrip("s"))
    return out


def check_negation_flip(text):
    """'The tool doesn't win on price. It wins because...' - deny one thing, then flip to the
    real claim with a pronoun and the same verb. Say the real claim once."""
    v = []
    sents = _sentences(text)
    for (ln, a), (_, b) in zip(sents, sents[1:]):
        if NEG.search(a) and PRONOUN_START.search(b) and len(a.split()) <= 16 and len(b.split()) <= 18:
            # the flip repeats the denied verb right after the pronoun: 'doesn't win ... It wins'
            m = NEG.search(a)
            denied = _stems(" ".join(a[m.end():].split()[:3]))
            verb = _stems(" ".join(b.split()[1:2]))
            if re.match(r"(?i)^(?:it|they|this|that|what)\b", b) and denied & verb:
                v.append((ln, "[BLOCK] negation flip ('X doesn't win on A. It wins because B') - drop the denial, state B"))
    return v


LABEL_PAIR = re.compile(r"(?i)(?:^|[.!?]\s+|\n)\s*(today|yesterday|before|old)\s*:\s*[^.\n]{2,70}\.\s*(next|tomorrow|after|new|soon)\s*:")


def check_mirrored_pair(text):
    """'Today: one team, one product. Next: one team, many products.' - a two-beat
    antithesis built from mirrored halves. Write the one claim plainly."""
    v = []
    for m in LABEL_PAIR.finditer(text):
        v.append((text[:m.start()].count("\n") + 1, "[BLOCK] label-colon antithesis ('Today: X. Next: Y.') - state the change in one plain sentence"))
    # the same two-word head repeated in short clauses: 'one team, one product ... one team, many products'
    for ln, line in enumerate(text.split("\n"), 1):
        if len(line.split()) > 24 or re.search(r"[`|\u201c\"=>]|https?:|\d", line):
            continue
        clauses = [c.strip().lower() for c in re.split(r"[.;:]", line) if c.strip()]
        heads = {}
        for c in clauses:
            words = re.findall(r"[a-z0-9₱$%']+", c)
            if 3 <= len(words) <= 5:
                heads.setdefault(" ".join(words[:2]), []).append(" ".join(words[2:]))
        if any(len(set(cs)) >= 2 for cs in heads.values()):
            v.append((ln, "[BLOCK] mirrored clauses (same two-word head, short halves) - a slogan beat; say it once in plain words"))
    return v


def check_fragment_run(text):
    """'5 people, 2 months, $40k in, $12k kept' - a run of verbless number fragments
    in place of a sentence. A noun list joined by 'and' passes."""
    v = []
    NUMWORD = re.compile(r"^[₱$]?\d[\d.,]*[kKmMbB%x]?\s+[a-z]{2,}")
    for ln, line in enumerate(text.split("\n"), 1):
        # data inventories in docs ('38 total, 26 fixed, 8 in progress') are bullets or long lines
        if re.match(r"\s*[|`_>*-]", line) or "`" in line or len(line.split()) > 30:
            continue
        for sent in re.split(r"(?<=[.!?:])\s+|\n", line):
            chunks = [c.strip() for c in re.split(r",", sent)]
            run = 0
            nums = 0
            for c in chunks:
                words = c.split()
                if 1 <= len(words) <= 3 and not re.search(r"(?i)\b(and|or)\b", c):
                    run += 1
                    nums += bool(NUMWORD.match(c))
                    if run >= 3 and nums >= 3:
                        v.append((ln, "[BLOCK] phrase list ('5 people, 2 months, $40k in') - write a sentence with a verb"))
                        break
                else:
                    run = nums = 0
            else:
                continue
            break
        # two-beat number headline: '5 people, 2 months: ...'
        if re.search(r"(?:^|[.!?]\s+)\d[\w.₱$%]*\s+\w+,\s+\d[\w.₱$%]*\s+\w+\s*:", line):
            v.append((ln, "[BLOCK] two-beat number label ('5 people, 2 months:') - put the numbers in a sentence"))
    return v


CONCEDE = re.compile(r"(?i)\b(?:the same|about the same|similar|close|equal|even)\b[^.\n]{0,70}?,\s*(?:they|it|we|he|she|this|[A-Za-z]+)\s+(?:just|simply|only|really)\s+\w+")


def check_concede_reveal(text):
    """'the margin is about the same, they just sell more' - concede, then reveal with
    'just'. Lead with the real point."""
    # 12-12: a sent email said "more or less the same in terms of scope, we just made the
    # content more detailed". "more or less" is his spoken hedge, not a twist set up for a reveal.
    return [(text[:m.start()].count("\n") + 1, "[BLOCK] concede-then-reveal ('about the same, they just ...') - lead with the real point")
            for m in CONCEDE.finditer(text)
            if not re.search(r"(?i)\bmore\s+or\s+less\s+$", text[:m.start()])]


SELF_GRADING = re.compile(r"\b(the number that matters|the most honest)\b", re.I)


def check_self_grading(text):
    """'the most honest review', 'the number that matters': grading your own honesty or
    importance reads as cheesy (author note 11-02). Say the fact and stop."""
    return [(text[:m.start()].count("\n") + 1, f"[BLOCK] self-grading ('{m.group(0)}') - state the fact and stop")
            for m in SELF_GRADING.finditer(text)]


# mid-sentence "prod settings not checked yet" stays allowed: only the line label is the tell
PAPERWORK = re.compile(r"(?im)^\s*not checked yet\s*:|\bprinted in the valley\b")


def check_paperwork(text):
    """A 'Not checked yet:' label in a document and a made-up colophon line: 'such an AI slop'
    (author notes 11-02). Leave the provenance out and let the page end on its content. House rule."""
    if not HOUSE:
        return []
    return [(text[:m.start()].count("\n") + 1, f"[BLOCK] paperwork line ('{m.group(0).strip()}') - cut it")
            for m in PAPERWORK.finditer(text)]


# "a team in Cebu", "built in Manila": where the maker sits is not the brand (author note 11-04).
# A branding opinion, not an AI tell, so house rule only.
# 11-09: "a software studio in Cebu" passed, since one adjective broke the match; "shipped from Cebu"
# and "Cebu-based" passed too. "a very weird AI tell is overemphasis on location and geography".
LOCATION_PITCH = re.compile(r"\b(?:(?:a|an|our|the|small)\s+(?:[\w-]+\s+){0,3}?(?:team|company|studio|startup|crew|agency|firm|consultancy|business|brand)\s+(?:based\s+)?(?:in|from|out of)|(?:proudly\s+)?(?:made|built|crafted|shipped|designed)\s+(?:with\s+love\s+)?(?:in|from|out of))\s+(?:the\s+)?(?!Slack|Notion|Figma|Agos|Claude|Codex|Go\b|Rust\b|React|Next|Production|Staging|Dev\b|Prod\b)[A-Z][a-z]+|\b(?!Web|Cloud|Browser|Server|Team|Agent|Text|Model)[A-Z][a-z]+-based\s+(?:team|company|studio|startup|agency|firm|brand)\b")


def check_location_pitch(text):
    """Selling the maker's city ("a team in Cebu"): 'why does a team in cebu matter - lol that is
    not part of our branding' (author note 11-04). Say what the team does, not where it sits."""
    if not HOUSE:
        return []
    return [(text[:m.start()].count("\n") + 1, f"[BLOCK] location pitch ('{m.group(0)}') - cut the place, say what the team does")
            for m in LOCATION_PITCH.finditer(text)]


# A "Still to decide" section at the end of a doc, deck or page: open calls parked for the reader
# instead of asked. His note 11-09: "i dont like always that we just put to be decided items at the
# end of the document etc - fix that systematically". His calls go to him as grill cards the turn the
# material is made; his answer goes into the section it belongs to; what waits on others sits in the
# timeline with an owner and a date. House rule.
PARKED_OPEN = re.compile(r"(?im)^[ \t#*>-]*(?:still to decide|still to be decided|still open|to be decided|open (?:questions|items|calls|decisions)|pending decisions|decisions pending|tbd|questions for (?:you|him|jarrhey))\b[^\n]{0,40}$")


def check_parked_open_items(text):
    """A heading line that parks open calls ('Still to decide', 'Open questions', 'TBD')."""
    if not HOUSE:
        return []
    return [(text[:m.start()].count("\n") + 1, f"[BLOCK] parked open items ('{m.group(0).strip()}') - grill him on each call now (decisions.mjs open), write his answer where the topic lives, put waits in the timeline")
            for m in PARKED_OPEN.finditer(text)]


# Slogan titles and personified product lines on slides and docs. His note 11-11 on the TSH FAQ
# deck: 'what do you mean we would put "One QR code, one page" huhuhu the cringe is so strong', and
# 'some sentences are so hard to understand'. A title says the actual thing ("A QR code in the
# building"), never a chant ("One X, one Y", "Search comes first") or a thing that waits or wants.
# 11-12 'one person, many hands' got into the team-wide deck inside a <p> and a JS string: the chant is
# any short standalone 'one X, one/many/every/all/no Y' (comma or period), on its own line, in a tag or in quotes.
SLOGAN_ONE_ONE = re.compile(r"""(?im)(?:^[ \t#*>-]*(?:"[\w-]+":\s*")?|>\s*|["'`]\s*)(?:one|single)\s+[\w-]+(?:\s+[\w-]+)?[,.]\s*(?:one|single|many|every|all|no|zero|countless)\s+[\w-]+(?:\s+[\w-]+)?[.!]?(?=\s*["'`<]|"?,?[ \t]*$)""")
SLOGAN_COMES_FIRST = re.compile(r'(?im)^[ \t#*>-]*(?:"[\w-]+":\s*")?[\w-]+(?:\s+[\w-]+){0,3}\s+comes?\s+first[.!]?"?,?[ \t]*$')
# 11-16 owner note on a client deck: a title such as "Where it is going, and what we build next" is slop,
# "phrase 1, phrase 2". A title line made of two wh-clauses joined by ", and".
WH_PAIR = re.compile(r'(?im)^[ \t#*>-]*(?:where|what|how|why|who|when)\b[^,\n?]{2,40},\s+and\s+(?:where|what|how|why|who|when)\b[^,\n?]{2,40}[.:]?[ \t]*$')
PERSONIFIED = re.compile(r'(?im)^[ \t#*>-]*(?:"[\w-]+":\s*")?(?:a|an|the)\s+(?:chatbot|bot|feature|page|form|release|phase|build|plan|tool|system|app)\s+(?:waits|wants|loves|knows|asks)\b')


def check_slogan_title(text):
    """Chant titles ('One QR code, one page', 'Search comes first') and products that wait or want."""
    out = []
    for rx, why in ((SLOGAN_ONE_ONE, "'one X, one Y' chant"), (SLOGAN_COMES_FIRST, "'X comes first' slogan"),
                    (PERSONIFIED, "a product that waits or wants"),
                    (WH_PAIR, "two wh-clauses paired as a title")):
        for m in rx.finditer(text):
            out.append((text[:m.start()].count("\n") + 1, f"[BLOCK] slogan title, {why} ('{m.group(0).strip()}') - say the actual thing in plain words"))
    return out


# 11-17 his note on a client deck: "so many AI slop like \"phrase, phrase\" this is like the 3rd time
# im calling it out". Real question: does a line stand as two noun bits split by a comma instead of a
# sentence ("Anna, mornings", "People, day one", "The home, day one to week three")? The deck audit
# (doc_audit.py) caught it only on Slides pushes; this catches it on every write.
PAIR_SKIP = re.compile(r"(?i)^(?:hi|hello|hey|thanks|thank you|ok|okay|yes|no|sure|sorry|dear|best|cheers|regards|sincerely|i|we|you|they|he|she|it|i'm|we're|it's|how|what|where|why|who|when)\b")


def check_phrase_pair(text):
    out = []
    for ln, line in enumerate(text.split("\n"), 1):
        l = re.sub(r"^[ \t]*(?:#{1,6}\s+|[-*>]\s+|\d+[.)]\s+)?", "", line).strip().strip("*_").strip()
        if not l or not l[0].isupper() or PAIR_SKIP.match(l) or re.search(r"[.!?;:|`{}()\[\]=<>/\\\"]", l):
            continue
        parts = l.split(", ")
        # a schedule gloss is a time, not a second noun bit ("Migration, in three weeks"; same exception as the heading-comma rule)
        if re.search(r",\s+in\s+(?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+(?:second|minute|hour|day|week|month|year|quarter)s?\b", l, re.I):
            continue
        # 11-22: "SAQ A, other fixes" heads a list in his own send to Rei; "X, other Y" is his
        if (len(parts) == 2 and len(l.split()) <= 8 and not re.match(r"other\s", parts[1]) and all(1 <= len(p.split()) <= 5 for p in parts)
                and not re.search(r"(?i)\b(and|or|but|so|then|is|are|was|were|has|have|will|can)\b|n't\b|\d", l)
                and not re.search(r"\d(:\d\d)?\s?(am|pm)\b|\d{4}", l, re.I)
                and not all(re.fullmatch(r"[\w'-]*[A-Z][\w'-]*", p) for p in parts)):
            out.append((ln, f"[BLOCK] 'phrase, phrase' fragment ('{l}') - write it as one plain sentence"))
    return out



# Our working notes left in a piece other people read. His note 11-27 on the client guide: "some of
# the content here looks like internal notes like 'No screenshot: needs a submitted test booking' - can
# we make this something i can share to people in the client team even ones without context". A line that
# starts with a missing-asset note or a note to ourselves is ours, not the reader's: get the asset or cut it.
INTERNAL_NOTE = re.compile(r"(?im)^[ \t#*>|-]*(?:\(|\[)?(?:no (?:screenshot|image|photo|picture|recording|video)(?: yet)?|(?:screenshot|image|photo|picture|recording) (?:pending|missing|to follow|tbd|needed)|note to self|internal note|todo|fixme)\s*[:\-)\]][^\n]{0,120}$")


def check_internal_notes(text):
    """A line that is our own working note ('No screenshot: needs ...', 'TODO:') in a piece for readers."""
    return [(text[:m.start()].count("\n") + 1, f"[BLOCK] internal note in a reader's piece ('{m.group(0).strip()[:60]}') - get the screenshot or fact now, or cut the line; the reader has no context for our to-dos")
            for m in INTERNAL_NOTE.finditer(text)]


# 12-12 keeper, from his open deslop notes (sync.py): four lines he called out that no check caught.
# Real question: does a heading or line pose as a slogan instead of saying the thing?
#   "that is the real limit now, more than the tools" (A5fb23911e): the "real X, more than Y" reveal
#   "What goes live, now to March" (A02e183d44): a wh-clause title with a comma tail
#   "Search, preview, and download" (Dmx76nnhs8789): a bare three-verb label line
#   "Behind the numbers and data sources" (Adfe8944fb): a "Behind the X" headline
REAL_X_MORE_THAN = re.compile(r"(?i)\bthe real (?:limit|problem|bottleneck|constraint|issue|cost|risk|work|question|job)\b[^.\n]{0,15}?,?\s+(?:more|rather|not)\s+than\b")
WH_COMMA_TITLE = re.compile(r"(?m)^[ \t#*>-]*(?:What|Where|How|Who|When|Why)\b[^,\n?.!]{2,30},\s+[^,\n?.!]{2,25}[.:]?[ \t]*$")
TRIPLE_LABEL = re.compile(r"(?m)^[ \t#*>-]*[A-Z][a-z]+, [a-z]+,? and [a-z]+\.?[ \t]*$")
BEHIND_THE = re.compile(r"(?m)^[ \t#*>-]*Behind the [\w -]{2,40}[ \t]*$")
# 12-16 keeper, his notes on a screens deck before it went out (flagged-why.jsonl 12-16):
#   "Intro 1 of 3": a numbered N of M caption; "Every main screen in Acme today, in order, ... Happy paths first.": a cover
#   line about the deck, not the app. Real question: does the line talk about the deck instead of showing the thing?
N_OF_M_CAPTION = re.compile(r"(?m)^[ \t#*>-]*[A-Z][a-z]+(?: [a-z]+)? \d+ of \d+[ \t]*$")
# 12-16 his deslop note on the same deck (flagged.txt): "Dec 16 test account, so lists start empty. Camera and contacts need a
#   real phone." says how the screens were captured, and the cover title "Acme today" ("Even the title is an ai tell").
DECK_NOTE = re.compile(r"(?i)\bevery (?:main )?screen\b[^.\n]{0,40}\bin order\b|\bhappy paths? first\b|\btest account, so\b|\bneeds? a real (?:phone|device)\b")
X_TODAY_TITLE = re.compile(r"(?m)^[ \t#*>-]*[A-Z][\w-]*(?: [A-Z][\w-]*)? today[ \t]*$")


# 12-21 keeper, the 5th note on it (a client proposal): "referencing sources, specific dates, etc for a specific document
#   is such an AI slop ... If i was the president and i see 'based on what we shared last oct 23' like what is that".
# Real question: does the line lean on a past meeting or deck the outside reader never saw, instead of standing on its own?
_MON = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
PROVENANCE_DATE = re.compile(r"(?i)\b(?:shared|presented|showed|sent|discussed|agreed|aligned|walked [\w ]{1,20} through)\b[^.\n]{0,60}?\b(?:on|last|in)\s+" + _MON + r"\s+\d{1,2}\b"
                             r"|\bbased on what we (?:shared|discussed|presented|showed|agreed)\b"
                             r"|\b" + _MON + r"\s+\d{1,2}\s+(?:concept|deck|call|meeting|sync|direction|presentation|workshop)\b")


def check_provenance_dates(text):
    return [(text[:m.start()].count("\n") + 1, f"[BLOCK] leans on a past meeting or date the reader never saw ('{m.group(0).strip()[:60]}') - say the thing itself so the piece stands on its own")
            for m in PROVENANCE_DATE.finditer(text)]


def check_title_tells(text):
    out = []
    for rx, why in ((REAL_X_MORE_THAN, "'the real X, more than Y' reveal"), (WH_COMMA_TITLE, "wh-clause title with a comma tail"),
                    (TRIPLE_LABEL, "bare three-word label line"), (BEHIND_THE, "'Behind the X' headline"),
                    (N_OF_M_CAPTION, "numbered N of M caption"), (DECK_NOTE, "a line about the deck, not the thing"),
                    (X_TODAY_TITLE, "'<name> today' title")):
        for m in rx.finditer(text):
            out.append((text[:m.start()].count("\n") + 1, f"[BLOCK] {why} ('{m.group(0).strip()[:70]}') - say what is there in a plain sentence"))
    return out


def check_shape_tells(text):
    return (check_negation_flip(text) + check_mirrored_pair(text)
            + check_fragment_run(text) + check_concede_reveal(text) + check_self_grading(text)
            + check_paperwork(text) + check_location_pitch(text) + check_parked_open_items(text) + check_slogan_title(text) + check_phrase_pair(text)
            + check_title_tells(text) + check_provenance_dates(text))
