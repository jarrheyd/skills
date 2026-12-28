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
    """Light and warm: red highest, blue lowest, a soft yellow cast. Pure, cool and true-neutral whites pass.
    12-26: the floor was r-b 8, so a ground of #F7F5F2 (r-b 5) and a well of #ECE8E3 passed and a video went out
    warm; his note: "The warm background makes it look very old maybe something more neutral like off white or gray etc".
    A neutral (#f4f4f2, #f5f5f4, #fafaf9) has r-b 2 or less and still passes."""
    return r >= 228 and g >= 220 and 190 <= b <= 250 and r >= g >= b and r > b and 4 <= r - b <= 60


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


# A page ground set from code: a React Native style or a theme token (backgroundColor: '#F7F5F2', ground: '#F7F5F2',
# colors.bg.page). a warm app ground lived in a .ts theme and tailwind config, which no CSS rule read.
# backgroundColor in a component (.tsx) also paints chips and avatars, so it counts only in a theme file (theme=True).
JS_TOKEN = r"bg(?:[A-Z]\w*|Color)?|ground|surface\w*|canvas\w*|paper|page(?:Bg|Background)?|screen(?:Bg|Background)|app(?:Bg|Background)"


def js_key(theme):
    keys = ("background(?:Color)?|" if theme == "named" else "") + JS_TOKEN
    return rf"(?<![\w-])['\"]?(?:{keys})['\"]?\s*:\s*['\"](#[0-9a-fA-F]{{3,8}})['\"]"


def cream_hits(content, theme=False):
    """Cream used as a background in CSS, a background-ish CSS variable, a JS style or theme key, or a Tailwind class."""
    # theme: False for CSS and markup; True for a .ts/.js file (ground tokens only); "named" for a file named like a
    # theme (theme, tokens, colors, palette, tailwind), where backgroundColor is the screen ground too
    if re.search(r"cream-ok|warm-ok", content, re.I):
        return []
    hits = []
    decl = r"(?i)(?:background(?:-color)?|--[\w-]*(?:bg|background|surface|paper|canvas|page|(?<!fore)ground)[\w-]*)\s*:\s*([^;{}]+)"
    # a theme file is read for its ground tokens only: CSS strings inside .js are often scene art (a game's sand), not a page
    for m in ([] if theme else re.finditer(decl, content)):
        c = _cream_value(m.group(1))
        if c:
            hits.append(c)
    for m in re.finditer(js_key(theme), content):
        rgb = hex_rgb(m.group(1))
        if rgb and is_cream(*rgb):
            hits.append(m.group(1))
    if theme:
        return _cream_msg(hits)
    for m in re.finditer(r"bg-\[#([0-9a-fA-F]{3,8})\]", content):
        rgb = hex_rgb(m.group(1))
        if rgb and is_cream(*rgb):
            hits.append("#" + m.group(1))
    hits += re.findall(rf"(?<![\w-]){TW_CREAM}(?![\w-])", content)
    return _cream_msg(hits)


def _cream_msg(hits):
    if not hits:
        return []
    shown = ", ".join(sorted(set(hits))[:3])
    return [f"cream background ({shown}) - he has turned down cream backgrounds on several projects and decks; "
            "use the brand's own surface (white, a cool neutral, or the brand color). A client brand that is cream: add a `cream-ok: <why>` comment. "
            "His 12-26 note: \"The warm background makes it look very old maybe something more neutral like off white or gray etc\"; "
            "try #f7f7f5, #f5f5f4 or #fafafa"]


def text_heavy(words, has_visual, limit=70):
    """A slide with more than `limit` words and no picture, chart, or video."""
    return words > limit and not has_visual
