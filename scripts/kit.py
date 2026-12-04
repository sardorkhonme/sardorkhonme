"""Shared design tokens for the profile SVGs: sardorkhon.me fonts, colours, text measuring.

Fonts are subset WOFF2 files in assets/fonts, embedded as base64 @font-face so GitHub's
<img> sandbox still renders Bricolage Grotesque and Inter.
"""
import base64, os
from functools import lru_cache

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONTS = os.path.join(ROOT, "assets", "fonts")

# Bricolage has no Cyrillic; those glyphs fall through to Inter (as on the site)
DISPLAY = "Bricolage, InterS, 'Bricolage Grotesque', Inter, system-ui, sans-serif"
BODY = "InterS, Inter, system-ui, -apple-system, sans-serif"

# family name in the SVG -> (file, weight)
FACES = {
    "b700": ("Bricolage", "bricolage-700", 700),
    "b800": ("Bricolage", "bricolage-800", 800),
    "i400": ("InterS", "inter-400", 400),
    "i600": ("InterS", "inter-600", 600),
    "i800": ("InterS", "inter-800", 800),
}

BRAND, BRAND2, BRAND_INK = "#21f1a8", "#12d593", "#0a1a14"

THEMES = {
    "light": dict(bg="#f6f4ee", bg2="#efece4", surface="#ffffff", ink="#131614", ink2="#3c4340", muted="#6b726e",
                  faint="#a3aba7", line="#131614", lineop=".1", accent="#0b8f62", pill="#131614", pillInk="#f6f4ee",
                  glow=".55",
                  tints=[("#d9f9ec", "#0b6e4c"), ("#ebe6ff", "#5a45c9"), ("#fff2c4", "#8a6500"),
                         ("#ffe2d3", "#b4502a"), ("#dcecff", "#2c62b8")]),
    "dark": dict(bg="#0e100f", bg2="#141715", surface="#171a18", ink="#f1f4f2", ink2="#c3cac6", muted="#8d9692",
                 faint="#5c6360", line="#ffffff", lineop=".09", accent="#21f1a8", pill="#f1f4f2", pillInk="#0e100f",
                 glow=".22",
                 tints=[("#123327", "#5ff5c0"), ("#231f3d", "#b9a9ff"), ("#352d12", "#ffd970"),
                        ("#3a2319", "#ffab85"), ("#172a40", "#8dbcff")]),
}


@lru_cache(None)
def _b64(file):
    with open(os.path.join(FONTS, file + ".woff2"), "rb") as f:
        return base64.b64encode(f.read()).decode()


def font_css(*keys):
    """@font-face rules for the given FACES keys (only embed what a file uses)."""
    out = []
    if any(k.startswith("b") for k in keys) and "i800" not in keys:
        keys = keys + ("i800",)  # Cyrillic fallback for display text
    for k in keys:
        fam, file, w = FACES[k]
        out.append(f"@font-face{{font-family:{fam};font-weight:{w};src:url(data:font/woff2;base64,{_b64(file)}) format('woff2')}}")
    return "".join(out)


@lru_cache(None)
def _font(key):
    from fontTools.ttLib import TTFont  # local-only dependency (brand.py)
    f = TTFont(os.path.join(FONTS, FACES[key][1] + ".woff2"))
    return f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm


def measure(text, key, size, spacing=0.0):
    cmap, hmtx, upm = _font(key)
    fb = _font("i800" if key.startswith("b") else key)
    w = 0.0
    for c in text:
        if ord(c) in cmap:
            w += hmtx[cmap[ord(c)]][0] / upm
        else:  # glyph comes from the fallback face
            w += fb[1][fb[0].get(ord(c), ".notdef")][0] / fb[2]
    return w * size + spacing * max(len(text) - 1, 0)


def wrap(text, key, size, width):
    lines, cur = [], ""
    for word in text.split():
        nxt = (cur + " " + word).strip()
        if cur and measure(nxt, key, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    if cur:
        lines.append(cur)
    return lines


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
