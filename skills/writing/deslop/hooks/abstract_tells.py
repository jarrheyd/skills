"""Abstract and clipped tells (2026-11-11, a reviewer's note).

The reviewer's words on "Ana follows her care" and "the app sees the care": "what do those mean
and why are they so superficial and abstract". Plus the clipped kind of specific that reads machine-made:
"check this, you get that", "Ana books appointment. Ben gets the plan.", "3 steps. 1 product.",
and "[phrase], [phrase]." None of these tripped the hook. Each check is tuned against his own
sends (scripts/regress.py: flagged.txt all block, his-sends-sample.txt stays clean).
"""

import re

ABSTRACT = (r"care|journey|experience|story|health|wellness|progress|momentum|clarity|value|impact|"
            r"outcomes?|flow|whole picture|big picture|full picture|picture|growth|potential|vision")
SEE_VERB = r"sees?|seeing|follows?|following|holds?|carries|carry|owns?|moves? with|meets?|keeps? up with|understands?|knows?"
ABSTRACT_OBJECT = re.compile(
    rf"\b(?i:{SEE_VERB})\s+(?i:the|her|his|their|your|our|every|each)\s+(?:{ABSTRACT})\b(?!\s+(?:plan|record|form|team|log|notes?|dashboard|tab|page|screen|report|bill|fee|number))")


def check_abstract_object(text):
    """'the app sees the care', 'Ana follows her care' - a verb aimed at an abstract noun.
    Say what is seen or followed: the record, the screen, the number, the next visit."""
    return [(text[:m.start()].count("\n") + 1,
             f"[BLOCK] abstract object ('{m.group(0)}') - what exactly? name the record, screen, number, or step")
            for m in ABSTRACT_OBJECT.finditer(text)][:3]


DO_YOU_GET = re.compile(
    r"(?im)(?:^|[.!?]\s+)(?:check|do|add|open|send|tap|pick|show|give|book|try|click|upload|connect|ask|set)\b[^,.!?\n]{0,30},\s+you(?:'ll| will)?\s+(?:get|see|have|keep|save|know|find)\b")


def check_do_you_get(text):
    """'Check this, you get that.' - the instruction-reward formula. Say what happens, with who and when."""
    return [(text[:m.start()].count("\n") + 1,
             "[BLOCK] do-this-you-get-that formula - say what happens, to whom, in a full sentence")
            for m in DO_YOU_GET.finditer(text)][:2]


FRAG = re.compile(r"^(?:[A-Z][a-z]+|\d[\w%$₱.,]*)\b[^,;:!?]*\.$")
CHATTY = re.compile(r"(?i)\b(?:i|im|i'm|ra|pa|na|diba|haha\w*|ok|okay|sige\w*|yes|no|lol|thanks|ty)\b")
# a status line or an instruction is plain, not a slogan (skill-sync 11-16: "Wrong code. 2 tries left."
# and "Three failed on login. Fix the selector and rerun." blocked in the hook's own tests)
STATUS = re.compile(r"(?i)\b(?:failed|passed|left|remaining|wrong|invalid|expired|missing|saved|sent|done|retry|rerun)\b")
DO = re.compile(r"(?i)^(?:fix|run|rerun|try|retry|open|check|add|use|send|tap|reload|sign|update|restart|remove)\b")


def check_clipped_pair(text):
    """'Maria books appointment. Bea gets the plan.' / '3 steps. 1 product.' - two clipped
    sentences of five words or fewer in a row, each a bare declarative. Join them with the
    reason or the link between them."""
    v = []
    for ln, line in enumerate(text.split("\n"), 1):
        s = line.strip()
        if not s or re.match(r"[|`>#*-]|\d+[.)]\s", s) or "`" in s or "..." in s or "\u2026" in s:
            continue
        sents = [x.strip() for x in re.split(r"(?<=\.)\s+", s) if x.strip()]
        for a, b in zip(sents, sents[1:]):
            wa, wb = len(a.split()), len(b.split())
            if 2 <= wa <= 5 and 2 <= wb <= 5 and FRAG.match(a) and FRAG.match(b) \
                    and not CHATTY.search(a + " " + b) and not STATUS.search(a + " " + b) and not DO.match(b):
                v.append((ln, f"[BLOCK] clipped pair ('{a} {b}') - two bare five-word sentences read as a slogan; join them with what links them"))
                break
    return v[:3]


PAIR_HEAD = r"every|each|no|more|less|fewer|faster|slower|better|one|zero|all|any|new|same|less"
VERBLESS_PAIR = re.compile(
    rf"(?i)(?:^|[.!?:]\s+|\n)\s*(?:[\w']+\s+){{0,4}}?\b((?:{PAIR_HEAD})\s+[a-z]+(?:\s+[a-z]+)?),\s+((?:{PAIR_HEAD})\s+[a-z]+(?:\s+[a-z]+)?)\s*[.!]")


def check_verbless_pair(text):
    """'Faster reviews, fewer handoffs.' / 'every booking, every result.' - a sentence that ends on
    two matching noun phrases instead of saying what changed. Name the number or the step."""
    return [(text[:m.start()].count("\n") + 1,
             f"[BLOCK] two-beat phrase pair ('{m.group(1)}, {m.group(2)}') - write what changed, with a number or a name")
            for m in VERBLESS_PAIR.finditer(text)][:2]


# 2026-11-26, his note on a roadmap slide titled "A slot that holds": "such ai slop copy".
# A noun given a bare intransitive verb as its whole promise ("a slot that holds", "a plan that sticks",
# "a price that works") reads as a tagline, not a fact. Say what happens: "the clinic confirms the time".
SLOGAN_VERB = r"holds|sticks|works|lands|matters|counts|delivers|scales|shows up|keeps up|adds up|clicks|sings|breathes|travels|lasts"
NOUN_THAT_VERBS = re.compile(rf"(?i)\b(?:a|an|the|one)\s+(?:[a-z]+\s+)?[a-z]+\s+that\s+(?:{SLOGAN_VERB})\s*(?:[.!?]|$)", re.M)


def check_noun_that_verbs(text):
    """'A slot that holds' / 'a plan that sticks' - a tagline built from a noun and a bare verb.
    Name what happens and who does it: 'the clinic confirms your time when you book'."""
    return [(text[:m.start()].count("\n") + 1,
             f"[BLOCK] tagline ('{m.group(0).strip()}') - say what happens and who does it, not a noun that 'holds' or 'works'")
            for m in NOUN_THAT_VERBS.finditer(text)][:2]


def check_abstract_tells(text):
    return (check_abstract_object(text) + check_do_you_get(text) + check_clipped_pair(text) + check_verbless_pair(text)
            + check_noun_that_verbs(text))
