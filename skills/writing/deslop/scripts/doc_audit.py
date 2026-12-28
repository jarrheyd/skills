#!/usr/bin/env python3
"""Read a Google Slides deck or Google Doc back and run the deslop checks on every line in it.

  doc_audit.py <presentation or document id or URL> [--out FILE] [--template-font] [--no-captions]

Why (2026-11-02): pushes over REST were gated only on "some deslop pass in the last 45 minutes",
on any file. Lines already in the deck, and lines typed straight into a batchUpdate, were never
read. This reads the live file, so what the reader opens is what gets checked.

Adds checks that only make sense across a whole deck:
- the "Label: subtitle" headline formula on three or more slides
- the same sentence opener on three or more lines
- house rule only: Arial anywhere, the font a file gets when nobody chose one (author note 11-02).
  --template-font skips this for a template we fill in that really is set in Arial.
Writes a stamp {"at", "file": id, "clean"} to ~/.claude/deslop-stamps.jsonl.
Exit 0 clean, 2 slop found, 1 could not read.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
import copy_slop_hook as H  # noqa: E402
from look_rules import is_cream, text_heavy  # noqa: E402

LAST = {}

STAMPS = os.path.expanduser("~/.claude/deslop-stamps.jsonl")


def token():
    return subprocess.run(["gcloud", "auth", "application-default", "print-access-token"],
                          capture_output=True, text=True).stdout.strip()


def get(url, tok):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def runs(el):
    out = []
    for t in (el.get("shape", {}).get("text", {}) or {}).get("textElements", []):
        if "textRun" in t:
            out.append(t["textRun"]["content"])
    for c in el.get("elementGroup", {}).get("children", []):
        out.extend(runs(c))
    for row in el.get("table", {}).get("tableRows", []):
        for cell in row.get("tableCells", []):
            for t in (cell.get("text", {}) or {}).get("textElements", []):
                if "textRun" in t:
                    out.append(t["textRun"]["content"])
            out.append("\n")
    return out


def slides_text(fid, tok):
    p = get(f"https://slides.googleapis.com/v1/presentations/{fid}", tok)
    LAST["slides"] = p
    pages = []
    for i, s in enumerate(p.get("slides", []), 1):
        els = sorted(s.get("pageElements", []), key=lambda e: (e.get("transform", {}).get("translateY", 0), e.get("transform", {}).get("translateX", 0)))
        lines = []
        for e in els:
            t = "".join(runs(e)).strip()
            if t:
                lines.extend(l.strip() for l in t.split("\n") if l.strip())
        notes = s.get("slideProperties", {}).get("notesPage", {}).get("pageElements", [])
        nt = "".join("".join(runs(e)) for e in notes).strip()
        pages.append((i, lines, nt))
    return p.get("title", ""), pages, slide_fonts(p), set()


def _rgb(fill):
    c = (fill or {}).get("solidFill", {}).get("color", {}).get("rgbColor")
    if c is None:
        return None
    return tuple(round(c.get(k, 0) * 255) for k in ("red", "green", "blue"))


def _area(e):
    t, z = e.get("transform", {}), e.get("size", {})
    return abs(z.get("width", {}).get("magnitude", 0) * t.get("scaleX", 1)) * abs(z.get("height", {}).get("magnitude", 0) * t.get("scaleY", 1))


def look_hits(p):
    """Looks he has turned down, read off the deck JSON (look_rules.py has the why).
    A cream page background (own, layout or master) or a shape covering most of the slide in cream;
    a slide with more than 70 words and no picture, chart, or video smaller than the whole slide."""
    W = p.get("pageSize", {}).get("width", {}).get("magnitude", 1)
    H_ = p.get("pageSize", {}).get("height", {}).get("magnitude", 1)
    full = W * H_
    pages = {x["objectId"]: x for x in p.get("layouts", []) + p.get("masters", [])}
    hits = []

    def bg(page):
        while page:
            f = page.get("pageProperties", {}).get("pageBackgroundFill")
            if f and f.get("propertyState", "RENDERED") != "INHERIT" and _rgb(f):
                return _rgb(f)
            nxt = page.get("slideProperties", {}).get("layoutObjectId") or page.get("layoutProperties", {}).get("masterObjectId")
            page = pages.get(nxt)
        return None

    def flat(els):
        for e in els:
            yield e
            yield from flat(e.get("elementGroup", {}).get("children", []))

    for i, s in enumerate(p.get("slides", []), 1):
        if s.get("slideProperties", {}).get("isSkipped"):
            continue
        els = list(flat(s.get("pageElements", [])))
        c = bg(s)
        big = [_rgb(e.get("shape", {}).get("shapeProperties", {}).get("shapeBackgroundFill")) for e in els if _area(e) >= 0.6 * full]
        if (c and is_cream(*c)) or any(b and is_cream(*b) for b in big):
            hits.append((i, "cream slide background: he has turned down cream backgrounds; use the brand's own surface"))
        words = sum(len("".join(runs(e)).split()) for e in s.get("pageElements", []))
        visual = any(("image" in e or "video" in e or "sheetsChart" in e) and _area(e) < 0.9 * full for e in els)
        if text_heavy(words, visual):
            hits.append((i, f"{words} words and nothing to look at: he asks for visual slides (11-20 'tooo wordy', 11-23 'more visual'); cut the words or show the thing"))
    return hits


def slide_fonts(p):
    """Characters per font on the slides. The API reports the inherited font on each run."""
    fonts = {}

    def walk(el):
        boxes = [el.get("shape", {}).get("text") or {}]
        boxes += [c.get("text") or {} for row in el.get("table", {}).get("tableRows", []) for c in row.get("tableCells", [])]
        for box in boxes:
            for t in box.get("textElements", []):
                run = t.get("textRun")
                if run and run["content"].strip():
                    f = run.get("style", {}).get("fontFamily", "")
                    fonts[f] = fonts.get(f, 0) + len(run["content"].strip())
        for c in el.get("elementGroup", {}).get("children", []):
            walk(c)

    for s in p.get("slides", []):
        for e in s.get("pageElements", []):
            walk(e)
    return fonts


def doc_paragraphs(content, in_table=False):
    """Every paragraph in a doc body, table cells included, each with whether it sits in a table."""
    for b in content:
        if "paragraph" in b:
            yield b["paragraph"], in_table
        for row in b.get("table", {}).get("tableRows", []):
            for cell in row.get("tableCells", []):
                yield from doc_paragraphs(cell.get("content", []), True)


def doc_read(d):
    """Lines, characters per font, and the lines in tables. A run with no font of its own takes its paragraph style's."""
    named = {n.get("namedStyleType"): n.get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "")
             for n in d.get("namedStyles", {}).get("styles", [])}
    lines, fonts, cells = [], {}, set()
    for para, in_table in doc_paragraphs(d.get("body", {}).get("content", [])):
        base = named.get(para.get("paragraphStyle", {}).get("namedStyleType")) or named.get("NORMAL_TEXT", "")
        t = ""
        for e in para.get("elements", []):
            run = e.get("textRun")
            if not run:
                continue
            t += run.get("content", "")
            if run.get("content", "").strip():
                f = run.get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily") or base or "Arial"  # Docs' default
                fonts[f] = fonts.get(f, 0) + len(run["content"].strip())
        if t.strip():
            lines.append(t.strip())
            if in_table:
                cells.add(t.strip())
    return lines, fonts, cells


def rendered_arial(fid, tok):
    """True when the file's PDF export embeds Arial. Unknown (no pdffonts, export failed) counts as no."""
    import tempfile
    try:
        req = urllib.request.Request(f"https://www.googleapis.com/drive/v3/files/{fid}/export?mimeType=application/pdf",
                                     headers={"Authorization": f"Bearer {tok}"})
        with urllib.request.urlopen(req, timeout=90) as r, tempfile.NamedTemporaryFile(suffix=".pdf") as t:
            t.write(r.read())
            t.flush()
            return "arial" in subprocess.run(["pdffonts", t.name], capture_output=True, text=True).stdout.lower()
    except Exception:
        return False


def has_dots(d):
    """True when a list draws a symbol, not a number. A Drive HTML import shows its dots as
    GLYPH_TYPE_UNSPECIFIED with no glyphSymbol and no counter in glyphFormat (BnK 2SV guide, 11-03)."""
    for li in d.get("lists", {}).values():
        for n in li.get("listProperties", {}).get("nestingLevels", [])[:1]:
            if n.get("glyphSymbol") or "%" not in n.get("glyphFormat", ""):
                return True
    return False


def doc_text(fid, tok):
    d = get(f"https://docs.googleapis.com/v1/documents/{fid}", tok)
    LAST["doc"] = d
    lines, fonts, cells = doc_read(d)
    # List numbers keep their own font after a Drive HTML import, and the API does not show which one renders.
    # The PDF export does: count an embedded Arial as one finding character.
    # A bullet dot has no Google Sans glyph and always falls back to Arial, so a doc with bullets cannot be read this way.
    dots = has_dots(d)
    if not dots and not any(f.lower() == "arial" for f in fonts) and rendered_arial(fid, tok):
        fonts["Arial"] = 1
    return d.get("title", ""), [(1, lines, "")], fonts, cells


def font_hits(fonts):
    if not H.HOUSE:
        return []
    arial = sum(n for f, n in fonts.items() if f.lower() == "arial")
    if not arial:
        return []
    return [(0, f"{arial} of {sum(fonts.values())} characters in Arial: set Google Sans, or the client's font on a client file")]


def repeated_phrases(pages, cells, n=4, at_least=4):
    # Real question: does the same wording repeat across the document so it reads as filler?
    # His 11-30 notes: "the roadmap phrase repeated 8 times" (RFI) and "So much repetitive stuff
    # tho... literally repeats the entire content" (commercials deck). A line regex never sees a
    # phrase that only repeats across pages, so this counts 4-word runs over the whole file.
    seen = {}
    for i, lines, _ in pages:
        for l in lines:
            if l in cells:
                continue
            w = re.findall(r"[a-z0-9'%$-]+", l.lower())
            for k in set(" ".join(w[j:j + n]) for j in range(len(w) - n + 1)):
                seen.setdefault(k, []).append(i)
    out, taken = [], []
    for k, where in sorted(seen.items(), key=lambda kv: -len(kv[1])):
        if len(where) < at_least or any(k in t or t in k for t in taken):
            continue
        if sum(1 for x in k.split() if x in STOP) >= n - 1:
            continue
        taken.append(k)
        out.append((0, f"'{k}' repeats {len(where)} times (pages {sorted(set(where))[:8]}): say it once, then refer back"))
    return out[:5]


STOP = {"the", "a", "an", "of", "to", "and", "in", "on", "for", "is", "it", "we", "our", "with", "that", "this", "be", "by", "as", "at", "or", "are", "will", "you", "your"}


def long_title_hits(pages, cells, cap=5):
    """Real question: can he read what a slide is about in one glance? His 11-30 note on the
    commercials deck: "each title on a slide should just be 5 words MAX ... tell the section
    title to prime what to expect not summarize it". The title is a slide's top line."""
    out = []
    for i, lines, _ in pages:
        if not lines or lines[0] in cells:
            continue
        n = len(re.findall(r"[\w'&/-]+", lines[0]))
        if n > cap:
            out.append((i, f"title has {n} words: \"{lines[0][:70]}\": cut it to {cap} words that name the section, not summarize it"))
    return out


SOURCE = re.compile(r"(?i)^(sources?|data|map data|credits?|image credits?|photos?)\s*[:\u2013\u2014-]\s*\S|openstreetmap contributors|\u00a9\s*openstreetmap")
FIGURE = re.compile(r"(?i)[\u20b1$\u20ac\u00a3]\s?\d|\d[\d,.]*\s?(%|[kmbt]\b|billion|million|trillion|thousand)")


def source_hits(pages, cells):
    """Real question: would he read a credits line on a slide as an AI tell? His 12-16 note on the Year of Wellness
    deck and page: "remove the source on the last part of open street map etc. remove unnecessary mention. sources is
    usually an AI tell - maybe only include it in the data slide about 1.47T spending". A source line holds unless
    another line on the same slide carries a figure (a peso, dollar, percent, or a number in millions to trillions)."""
    out = []
    for i, lines, _ in pages:
        src = [l for l in lines if l not in cells and SOURCE.search(l)]
        if src and not any(FIGURE.search(l) for l in lines if l not in src):
            out.append((i, f"[BLOCK] source line on a slide with no figure ('{src[0][:60]}') - he reads sources as an AI tell (12-16); keep one only beside the number it backs"))
    return out


def cell_text(cell):
    return " ".join(r.get("textRun", {}).get("content", "") for p in cell.get("content", [])
                    for r in p.get("paragraph", {}).get("elements", [])).strip()


def one_owner_hits(d):
    # Real question: did we copy one name into every row instead of reading who owns each item?
    # His 11-26 note on a plan: "why is the owner all drew tho?". Owners come from now.md
    # "Who owns" and the ticket assignee, one per item; a column with one name on 5+ rows gets checked.
    out = []
    def tables(content):
        for b in content:
            if "table" in b:
                yield b["table"]
                for row in b["table"].get("tableRows", []):
                    for c in row.get("tableCells", []):
                        yield from tables(c.get("content", []))
    for t in tables(d.get("body", {}).get("content", [])):
        rows = [[cell_text(c) for c in r.get("tableCells", [])] for r in t.get("tableRows", [])]
        if len(rows) < 6:
            continue
        for col, h in enumerate(rows[0]):
            if not re.search(r"(?i)\b(owner|assignee|assigned|pic|responsible|lead)\b", h):
                continue
            vals = [r[col] for r in rows[1:] if col < len(r) and r[col]]
            if len(vals) >= 5:
                top = max(set(vals), key=vals.count)
                if vals.count(top) >= 0.9 * len(vals):
                    out.append((0, f"'{h}' column names {top} on {vals.count(top)} of {len(vals)} rows: check each row against now.md Who owns and the ticket assignee"))
    return out


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    m = re.search(r"/(presentation|document)/d/([\w-]+)", argv[0])
    kind, fid = (m.group(1), m.group(2)) if m else (None, argv[0])
    tok = token()
    try:
        if kind == "document":
            title, pages, fonts, cells = doc_text(fid, tok)
        else:
            try:
                title, pages, fonts, cells = slides_text(fid, tok)
            except Exception:
                title, pages, fonts, cells = doc_text(fid, tok)
    except Exception as e:
        print(f"could not read {fid}: {e}", file=sys.stderr)
        return 1
    hits = [] if "--template-font" in argv else font_hits(fonts)
    if "slides" in LAST:
        hits += look_hits(LAST["slides"])
        hits += long_title_hits(pages, cells)
        hits += source_hits(pages, cells)
        if "--no-captions" not in argv:
            import tempfile
            from captions import caption_hits
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    hits += caption_hits(LAST["slides"], tmp)
                except Exception as e:  # a failed image fetch or OCR leaves the captions unread: said once, not a finding
                    print(f"captions not checked ({type(e).__name__}: {str(e)[:80]}); read them against the screenshots", file=sys.stderr)
    if "doc" in LAST:
        hits += one_owner_hits(LAST["doc"])
    alltext = []
    for i, lines, notes in pages:
        body = "\n".join(lines)
        alltext.append(body)
        for ln, msg in H.run_send_checks(body, "doc") + H.check_interface_narration(body):
            hits.append((i, msg))
        if notes:
            for ln, msg in H.run_send_checks(notes, "prose"):  # speaker notes are the presenter's own working text
                hits.append((i, "speaker notes: " + msg))
    heads = [(i, l[0]) for i, l, _ in pages if l]
    colon = [(i, h) for i, h in heads if re.match(r"^[^:]{2,40}: \S", h)]
    if len(colon) >= 3:
        hits.append((0, f"'Label: subtitle' headline on {len(colon)} slides ({', '.join(str(i) for i, _ in colon)}): write each headline as one plain sentence"))
    # Real question: does any line read as a "phrase, phrase" fragment instead of a sentence?
    # He called it out 3+ times on 11-17 (client deck) after it sat in the taste rules unchecked.
    # Heuristic: a short line with no end punctuation split by one comma into two short noun bits
    # ("Anna, mornings", "The home, day one to week three"), or a 1-3 word label closed by a
    # period then a sentence ("Week one. She only talks"). Times like "Day 2, 8:15 pm" pass.
    for i, lines, _ in pages:
        for l in lines:
            if l in cells:
                continue
            parts = l.split(", ")
            if (len(parts) == 2 and not re.search(r"[.!?]$", l) and len(l.split()) <= 8
                    and all(1 <= len(p.split()) <= 5 for p in parts)
                    and not re.search(r"\d(:\d\d)?\s?(am|pm)\b", l, re.I)):
                hits.append((i, f"'phrase, phrase' fragment: \"{l}\": write it as one plain sentence"))
            elif re.match(r"^[A-Z][\w']*(?: [\w']+){0,2}\. [A-Z]", l):
                hits.append((i, f"label-period fragment: \"{l[:60]}\": fold the label into the sentence"))
    openers = {}
    for i, lines, _ in pages:
        for l in lines:
            w = " ".join(l.split()[:2]).lower()
            if len(l.split()) > 3 and l not in cells:  # rows in a table repeat their opener on purpose
                openers.setdefault(w, []).append(i)
    for w, where in openers.items():
        if len(where) >= 3:
            hits.append((0, f"{len(where)} lines open with '{w}' (slides {sorted(set(where))})"))
    hits += repeated_phrases(pages, cells)
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    if out:
        with open(out, "w") as f:
            for i, lines, notes in pages:
                f.write(f"## {i}\n" + "\n".join(lines) + ("\n[notes] " + notes if notes else "") + "\n\n")
    with open(STAMPS, "a") as f:
        f.write(json.dumps({"at": time.time(), "file": fid, "clean": not hits, "tool": "doc_audit"}) + "\n")
    print(f"{title}: {len(pages)} page(s), {len(hits)} finding(s)")
    for i, msg in hits:
        print(f"  slide {i}: {msg}" if i else f"  deck: {msg}")
    return 2 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
