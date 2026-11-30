"""Look rules he has turned down more than once, as checks a machine can run.

Real question each one stands in for:
- cream: "is the page background the warm off-white he keeps rejecting?" (11-22 "Can we not
  have a cream background?", repeated on more than one client project).
- text_heavy: "is this slide a wall of words with nothing to look at?" (11-23 "yes but i wonder how to
  make this more visual", 11-20 "tooo wordy, we need it to be very visual").
Used by design_slop_hook.py (HTML/CSS/JSX writes) and doc_audit.py (Google Slides).
Escape hatch for a client brand that really is cream: put `cream-ok` and the reason in a comment.
"""
import re

NAMED = {"beige": "f5f5dc", "ivory": "fffff0", "linen": "faf0e6", "oldlace": "fdf5e6", "cornsilk": "fff8dc",
         "floralwhite": "fffaf0", "antiquewhite": "faebd7", "seashell": "fff5ee", "papayawhip": "ffefd5",
         "blanchedalmond": "ffebcd", "bisque": "ffe4c4", "wheat": "f5deb3", "lightyellow": "ffffe0"}
TW_CREAM = r"bg-(?:amber|orange|yellow)-(?:50|100)"


def is_cream(r, g, b):
    """Light and warm: red highest, blue lowest, a clear but soft yellow cast. Pure and cool whites pass."""
    return r >= 236 and g >= 222 and 190 <= b <= 240 and r >= g >= b and 8 <= r - b <= 60


def hex_rgb(h):
    h = h.lstrip("#").lower()
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    if len(h) not in (6, 8) or not re.fullmatch(r"[0-9a-f]+", h):
        return None
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _cream_value(v):
    for name, hx in NAMED.items():
        if re.search(rf"(?<![\w-]){name}(?![\w-])", v, re.I):
            return name
    for hx in re.findall(r"#([0-9a-fA-F]{3,8})\b", v):
        rgb = hex_rgb(hx)
        if rgb and is_cream(*rgb):
            return "#" + hx
    for r, g, b in re.findall(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", v):
        if is_cream(int(r), int(g), int(b)):
            return f"rgb({r},{g},{b})"
    return None


def cream_hits(content):
    """Cream used as a background in CSS, a background-ish CSS variable, or a Tailwind class."""
    if re.search(r"cream-ok", content, re.I):
        return []
    hits = []
    decl = r"(?i)(?:background(?:-color)?|--[\w-]*(?:bg|background|surface|paper|canvas|page)[\w-]*)\s*:\s*([^;{}]+)"
    for m in re.finditer(decl, content):
        c = _cream_value(m.group(1))
        if c:
            hits.append(c)
    for m in re.finditer(r"bg-\[#([0-9a-fA-F]{3,8})\]", content):
        rgb = hex_rgb(m.group(1))
        if rgb and is_cream(*rgb):
            hits.append("#" + m.group(1))
    hits += re.findall(rf"(?<![\w-]){TW_CREAM}(?![\w-])", content)
    if not hits:
        return []
    shown = ", ".join(sorted(set(hits))[:3])
    return [f"cream background ({shown}) - he has turned down cream backgrounds on several projects and decks; "
            "use the brand's own surface (white, a cool neutral, or the brand color). A client brand that is cream: add a `cream-ok: <why>` comment"]


def text_heavy(words, has_visual, limit=70):
    """A slide with more than `limit` words and no picture, chart, or video."""
    return words > limit and not has_visual
