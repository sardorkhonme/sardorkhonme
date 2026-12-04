#!/usr/bin/env python3
"""Static brand art for the profile README, in the sardorkhon.me palette.

Writes assets/header-{light,dark}.svg and assets/cta-{light,dark}.svg.
Illustrations are embedded (base64 WebP) so GitHub renders them inside the SVG.
Usage: python3 scripts/brand.py   (needs Pillow, run locally when copy changes)
"""
import base64, io, os
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ART = os.path.join(ROOT, "assets", "art")
FONT = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'SF Mono',Menlo,Consolas,monospace"
ROLES = ["Frontend dasturchi", "Flutter dasturchi", "UI/UX dizayner", "Mobile dasturchi", "Full Stack dasturchi"]

THEMES = {
    "light": dict(bg="#f6f4ee", surface="#ffffff", ink="#131614", ink2="#3c4340", muted="#6b726e", line="#13161414",
                  pill="#131614", pillInk="#f6f4ee", glow=".55"),
    "dark": dict(bg="#0e100f", surface="#171a18", ink="#f1f4f2", ink2="#c3cac6", muted="#8d9692", line="#ffffff17",
                 pill="#f1f4f2", pillInk="#0e100f", glow=".22"),
}


def embed(name, width):
    im = Image.open(os.path.join(ART, name)).convert("RGBA")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=82, method=6)
    return im.size, "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def header(t, hero):
    (hw, hh), src = hero
    n = len(ROLES)
    step = 2.6
    total = step * n
    roles = []
    for i, r in enumerate(ROLES):
        a, b = i / n * 100, (i + 1) / n * 100
        roles.append(
            f'<text class="r" x="344" y="351" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="25" fill="{t["pillInk"]}" '
            f'style="animation-delay:{i * step:.1f}s">{r}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="460" viewBox="0 0 1200 460" fill="none">
<defs>
  <radialGradient id="sun" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(960 150) scale(380)">
    <stop offset="0" stop-color="#b7ffe3"/><stop offset=".45" stop-color="#21f1a8"/><stop offset="1" stop-color="#21f1a8" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="{t["muted"]}" fill-opacity=".35"/></pattern>
  <clipPath id="card"><rect width="1200" height="460" rx="32"/></clipPath>
  <style>
    .up{{opacity:0;animation:up .9s cubic-bezier(.16,1,.3,1) forwards}}
    @keyframes up{{from{{opacity:0;transform:translateY(18px)}}to{{opacity:1;transform:none}}}}
    .mk{{transform-origin:238px 0;transform:scaleX(0);animation:mk 1s cubic-bezier(.16,1,.3,1) .9s forwards}}
    @keyframes mk{{to{{transform:scaleX(1)}}}}
    .r{{opacity:0;animation:role {total:.1f}s infinite}}
    @keyframes role{{0%{{opacity:0;transform:translateY(10px)}}2%,{100 / n - 3:.1f}%{{opacity:1;transform:none}}{100 / n:.1f}%,100%{{opacity:0;transform:translateY(-10px)}}}}
    .fl{{animation:fl 6s ease-in-out infinite}}@keyframes fl{{50%{{transform:translateY(-10px)}}}}
    .dot{{animation:dot 2s ease-out infinite;transform-origin:62px 72px}}@keyframes dot{{0%{{transform:scale(1);opacity:.6}}100%{{transform:scale(3);opacity:0}}}}
  </style>
</defs>
<g clip-path="url(#card)">
  <rect width="1200" height="460" fill="{t["bg"]}"/>
  <circle cx="960" cy="150" r="380" fill="url(#sun)" opacity="{t["glow"]}"/>
  <rect x="0" y="330" width="220" height="130" fill="url(#dots)"/>
</g>
<rect x=".5" y=".5" width="1199" height="459" rx="31.5" stroke="{t["line"]}"/>

<g class="up" style="animation-delay:.05s">
  <rect x="44" y="52" width="232" height="40" rx="20" fill="{t["surface"]}" stroke="{t["line"]}"/>
  <circle class="dot" cx="62" cy="72" r="5" fill="#12d593"/><circle cx="62" cy="72" r="5" fill="#12d593"/>
  <text x="78" y="78" font-family="{FONT}" font-weight="600" font-size="16" fill="{t["ink2"]}">Dasturchi va dizayner</text>
</g>
<text class="up" style="animation-delay:.15s" x="48" y="140" font-family="{FONT}" font-weight="500" font-size="26" fill="{t["muted"]}">Salom, men</text>
<text class="up" style="animation-delay:.25s" x="44" y="212" textLength="430" lengthAdjust="spacingAndGlyphs" font-family="{FONT}" font-weight="800" font-size="78" fill="{t["ink"]}">Sardorxon</text>
<g class="up" style="animation-delay:.35s">
  <rect class="mk" x="40" y="268" width="364" height="22" rx="6" fill="#21f1a8" transform="skewX(-8)"/>
  <text x="44" y="288" textLength="356" lengthAdjust="spacingAndGlyphs" font-family="{FONT}" font-weight="800" font-size="78" fill="{t["ink"]}">Valiyev</text>
</g>
<g class="up" style="animation-delay:.5s">
  <circle cx="72" cy="343" r="26" stroke="{t["ink"]}" stroke-opacity=".25" stroke-width="1.5"/>
  <path d="M62 343h20M74 335l8 8-8 8" stroke="{t["ink"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="112" y="317" width="464" height="52" rx="26" fill="{t["pill"]}"/>
  {"".join(roles)}
</g>
<text class="up" style="animation-delay:.6s" x="48" y="414" font-family="{FONT}" font-size="18" fill="{t["ink2"]}">Zamonaviy, tez va chiroyli veb-saytlar va mobil ilovalar yarataman.</text>

<g class="fl"><image href="{src}" x="{1160 - hw}" y="{455 - hh}" width="{hw}" height="{hh}"/></g>
</svg>
'''


def cta(t, person):
    (pw, ph), src = person
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="340" viewBox="0 0 1200 340" fill="none">
<defs>
  <clipPath id="c"><rect width="1200" height="340" rx="32"/></clipPath>
  <style>.fl{{animation:fl 5s ease-in-out infinite}}@keyframes fl{{50%{{transform:translateY(-6px)}}}}
  .spin{{transform-origin:1110px 30px;animation:sp 40s linear infinite}}@keyframes sp{{to{{transform:rotate(360deg)}}}}</style>
</defs>
<g clip-path="url(#c)">
  <rect width="1200" height="340" fill="#21f1a8"/>
  <circle class="spin" cx="1110" cy="30" r="190" stroke="#0a1a14" stroke-opacity=".16" stroke-width="2"/>
  <g class="fl"><image href="{src}" x="{1150 - pw}" y="{344 - ph}" width="{pw}" height="{ph}"/></g>
</g>
<text x="64" y="86" font-family="{FONT}" font-weight="700" font-size="16" letter-spacing="2" fill="#0a1a14" fill-opacity=".7">KELING BOSHLAYLIK</text>
<text x="60" y="160" font-family="{FONT}" font-weight="800" font-size="56" letter-spacing="-1.5" fill="#0a1a14">Loyihangizni birga</text>
<text x="60" y="222" font-family="{FONT}" font-weight="800" font-size="56" letter-spacing="-1.5" fill="#0a1a14">hayotga tatbiq etaylik</text>
<rect x="64" y="252" width="236" height="52" rx="26" fill="#0a1a14"/>
<text x="182" y="285" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="18" fill="#ffffff">sardorkhon.me  →</text>
</svg>
'''


if __name__ == "__main__":
    hero = embed("hero.png", 520)
    person = embed("cta.png", 300)
    for name, t in THEMES.items():
        open(os.path.join(ROOT, "assets", f"header-{name}.svg"), "w").write(header(t, hero))
        pass
    open(os.path.join(ROOT, "assets", "cta.svg"), "w").write(cta(THEMES["light"], person))
    print("ok")
