"""Screen-tour captions in the app's own words (job Jmxsqk31tabc2).

His 12-16 notes on the screens deck flagged captions under app screenshots that describe the screen
instead of using the screen's own text ("Who it is shared with", "Pick who to ask", "One range picked", "More of Home",
"Typing a language", "Log in with a text code or passkey"). A line check cannot judge these without the picture, so this
reads the words in each screenshot with Apple Vision (vendor/ocr.swift, compiled on first use) and holds a caption with a
word the screen does not show.

Real question: would he read this caption as our description of the screen instead of the screen's own words?
"""
import os
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "vendor", "ocr.swift")
BIN = os.path.join(HERE, "vendor", "ocr")
EMU = 12700
STOP = set("a an the of to and in on for is it its with your you my our this that by as at or be are from".split())
# status bar and navigation the OCR reads on every screen; never a caption source
CHROME = re.compile(r"^(\d{1,2}:\d{2}|skip|skip for now|back|<|>|continue|save|save as draft|edit|done|cancel|acme|•ll|\W+)$", re.I)


def words(s):
    return [w for w in re.findall(r"[a-z0-9']+", s.lower()) if w not in STOP and not w.isdigit()]


def stem(w):
    w = w.replace("'", "")
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def near(a, b):
    """One letter off, for OCR misreads ('Circie' for 'Circle') on words of 5+ letters."""
    if abs(len(a) - len(b)) > 1 or min(len(a), len(b)) < 5:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def screen_title(screen):
    """The first line of 2 to 7 words that is not status bar or navigation: usually the screen's own heading."""
    lines = [l.strip() for l in screen.split("\n") if l.strip() and not CHROME.match(l.strip())]
    for line in lines:
        if 2 <= len(re.findall(r"[A-Za-z]{2,}", line)) and len(line.split()) <= 7 and not line.endswith(","):
            return line.rstrip("?.!")
    return ""


def caption_gap(caption, screen):
    """The caption words the screen does not show, or [] when it uses the screen's own words or the screen text is too
    thin to judge (a splash or photo with under 3 words read). Pure."""
    cw = [stem(w) for w in words(re.sub(r"^\s*\d+[.)]\s*", "", caption))]
    sw = {stem(w) for w in words(screen)}
    if len(sw) < 3 or not cw:
        return []
    return [w for w in cw if w not in sw and not any(near(w, x) for x in sw)]


def pairs(p):
    """(slide number, caption, image url) for each screenshot with a text box right under it."""
    out = []
    for i, s in enumerate(p.get("slides", []), 1):
        if s.get("slideProperties", {}).get("isSkipped"):
            continue
        imgs, txt = [], []
        for e in s.get("pageElements", []):
            t, z = e.get("transform", {}), e.get("size", {})
            box = (t.get("translateX", 0), t.get("translateY", 0),
                   z.get("width", {}).get("magnitude", 0) * abs(t.get("scaleX", 1)), z.get("height", {}).get("magnitude", 0) * abs(t.get("scaleY", 1)))
            if "image" in e and e["image"].get("contentUrl"):
                imgs.append((box, e["image"]["contentUrl"]))
            elif "shape" in e:
                tx = "".join(r.get("textRun", {}).get("content", "") for r in e["shape"].get("text", {}).get("textElements", [])).strip()
                if tx:
                    txt.append((box, tx))
        for (x, y, w, h), url in imgs:
            # a portrait screenshot (taller than wide) with a short text box starting within 60pt under it
            if h < w:
                continue
            under = [tx for (tx_x, tx_y, tx_w, _), tx in txt if x <= tx_x + tx_w / 2 <= x + w and 0 <= tx_y - (y + h) <= 60 * EMU and len(tx.split()) <= 10]
            if under:
                out.append((i, under[0].replace("\n", " "), url))
    return out


def ocr_bin():
    """The compiled Vision OCR, built once from vendor/ocr.swift; None when swiftc is missing or fails."""
    if os.path.exists(BIN) and os.path.getmtime(BIN) >= os.path.getmtime(SRC):
        return BIN
    try:
        r = subprocess.run(["swiftc", "-O", SRC, "-o", BIN], capture_output=True, text=True, timeout=180)
        return BIN if r.returncode == 0 else None
    except Exception:
        return None


def _fetch(url, path):
    with urllib.request.urlopen(url, timeout=30) as r, open(path, "wb") as f:
        f.write(r.read())


def caption_hits(p, tmp):
    """[(slide, message)] for captions with words their screenshot does not show. Writes the images into tmp."""
    ps = pairs(p)
    if not ps:
        return []
    exe = ocr_bin()
    if not exe:  # a skipped check is no finding: say it on stderr so a clean deck still passes
        print("captions not checked: the Vision OCR helper did not build (needs swiftc on macOS); read each caption against its screenshot by eye", file=sys.stderr)
        return []
    files = [os.path.join(tmp, f"cap{n}.png") for n in range(len(ps))]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda a: _fetch(a[0], a[1]), [(u, f) for (_, _, u), f in zip(ps, files)]))
    out = subprocess.run([exe] + files, capture_output=True, text=True, timeout=600).stdout.split("=====\n")
    hits = []
    for (i, cap, _), screen in zip(ps, out):
        gap = caption_gap(cap, screen)
        if gap:
            t = screen_title(screen)
            hits.append((i, f"[BLOCK] caption in our words, not the screen's ('{cap[:50]}': the screen does not say {', '.join(gap[:3])})"
                            f" - use the app's own text on that screen{f', e.g. {t!r}' if t else ''} (his 12-16 deck note)"))
    return hits
