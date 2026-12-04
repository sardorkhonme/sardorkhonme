#!/usr/bin/env python3
"""Static brand art for the profile README, in the sardorkhon.me design system.

Writes (light + dark) header, section titles, contact buttons, about + tech cards,
project cards and the CTA into assets/. Fonts and images are embedded so GitHub's
<img> sandbox renders them. Run locally when copy changes:
    pip install pillow fonttools brotli && python3 scripts/brand.py
"""
import base64, io, os
from PIL import Image
from kit import ROOT, DISPLAY, BODY, BRAND, BRAND2, BRAND_INK, THEMES, font_css, measure, wrap, esc

ART = os.path.join(ROOT, "assets", "art")
OUT = os.path.join(ROOT, "assets", "ui")
ROLES = ["Frontend dasturchi", "Flutter dasturchi", "UI/UX dizayner", "Mobile dasturchi", "Full Stack dasturchi"]

PROJECTS = [
    ("tayyorr-plus", "tayyorr+", "Tayyorr xizmatlarini birlashtiruvchi ekotizim: Tayyorr.uz, Tayyorr SMM, Tayyorr Cinema va mobil ilova.",
     ["TypeScript", "Next.js", "React", "Tailwind CSS", "Prisma"]),
    ("tayyorr-uz", "Tayyorr.uz", "Talabalar uchun marketpleys: prezentatsiya, referat, kurs ishi va diplom ishini ishonchli tayyorlovchilarga buyurtma qiling.",
     ["TypeScript", "Next.js 15", "React", "Tailwind CSS", "Prisma"]),
    ("tayyorr-smm", "Tayyorr SMM", "Instagram, Telegram, TikTok, YouTube va boshqa tarmoqlar uchun obunachi, layk va ko'rishlar — bir necha daqiqada.",
     ["TypeScript", "Next.js 15", "React", "Tailwind CSS", "Prisma"]),
    ("tayyorr-cinema", "Tayyorr Cinema", "Tayyorr Cinema va hamkorlar ishlab chiqargan o'zbek seriallari, kinolari va multfilmlari platformasi.",
     ["TypeScript", "Next.js 15", "React", "Tailwind CSS", "Prisma"]),
    ("tayyorr-app", "Tayyorr mobil ilovasi", "tayyorr+ ekotizimining Android ilovasi: Tayyorr.uz, Tayyorr SMM va Tayyorr Cinema — bitta ilovada.",
     ["Dart", "Flutter", "flutter_bloc", "Dio", "Hive"]),
    ("fond-mahalla", "“Mahalla” xayriya jamoat fondi", "Fond faoliyati, xayriya loyihalari, yangiliklar va ochiq ma’lumotlarni bir joyda taqdim etuvchi veb-sayt.",
     ["Next.js 15", "React", "TypeScript", "Tailwind CSS", "Prisma"]),
]

SECTIONS = ["Men haqimda", "Texnologiyalar", "Men qilgan ishlar", "GitHub'dagi faolligim", "Keling, gaplashamiz"]

ICONS = {  # 24px grid, stroked
    "site": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.9 5.5 3.9 9s-1.3 6.5-3.9 9c-2.6-2.5-3.9-5.5-3.9-9S9.4 5.5 12 3z"/>',
    "telegram": '<path d="M21.2 4.2 2.9 11.3c-.8.3-.8 1.4 0 1.7l4.6 1.6 1.8 5.6c.2.7 1.1.9 1.6.4l2.6-2.5 4.8 3.5c.6.4 1.4.1 1.6-.6L22.6 5.6c.2-.9-.6-1.7-1.4-1.4z"/><path d="m7.5 14.6 10-7.1-7.6 8.6"/>',
    "kanal": '<path d="M4 10v4a1 1 0 0 0 1 1h2l6 4.5V4.5L7 9H5a1 1 0 0 0-1 1z"/><path d="M17 8.5a5 5 0 0 1 0 7M19.5 6a8.5 8.5 0 0 1 0 12"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-up": '<path d="M7 17 17 7M8 7h9v9"/>',
}


def icon(name, x, y, size, color, sw=2):
    s = size / 24
    return (f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{color}" color="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def svg(w, h, body, fonts, extra_css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">'
            f'<defs><style>{font_css(*fonts)}{extra_css}</style></defs>{body}</svg>\n')


def embed_png(name, width):
    im = Image.open(os.path.join(ART, name)).convert("RGBA")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=82, method=6)
    return im.size, "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def embed_jpg(path, width):
    im = Image.open(path).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=80, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def stroke(t):
    return f'stroke="{t["line"]}" stroke-opacity="{t["lineop"]}"'


# ---------- header ----------
def header(t, hero):
    (hw, hh), src = hero
    n, step = len(ROLES), 2.6
    total = step * n
    roles = "".join(
        f'<text class="r" x="344" y="352" text-anchor="middle" font-family="{BODY}" font-weight="600" font-size="23" '
        f'fill="{t["pillInk"]}" style="animation-delay:{i * step:.1f}s">{r}</text>' for i, r in enumerate(ROLES))
    chip = "Dasturchi va dizayner"
    chip_w = 58 + measure(chip, "i600", 16)
    name_w = measure("Valiyev", "b800", 84, -2.5)
    css = (".up{opacity:0;animation:up .9s cubic-bezier(.16,1,.3,1) forwards}"
           "@keyframes up{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}"
           ".mk{transform-origin:40px 0;transform:scaleX(0);animation:mk 1s cubic-bezier(.16,1,.3,1) .9s forwards}"
           "@keyframes mk{to{transform:scaleX(1)}}"
           f".r{{opacity:0;animation:role {total:.1f}s infinite}}"
           f"@keyframes role{{0%{{opacity:0;transform:translateY(10px)}}2%,{100 / n - 3:.1f}%{{opacity:1;transform:none}}{100 / n:.1f}%,100%{{opacity:0;transform:translateY(-10px)}}}}"
           ".fl{animation:fl 6s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-10px)}}"
           ".dot{animation:dot 2s ease-out infinite;transform-origin:64px 72px}@keyframes dot{0%{transform:scale(1);opacity:.6}100%{transform:scale(3);opacity:0}}")
    body = f'''
<radialGradient id="sun" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(960 150) scale(380)">
  <stop offset="0" stop-color="#b7ffe3"/><stop offset=".45" stop-color="{BRAND}"/><stop offset="1" stop-color="{BRAND}" stop-opacity="0"/>
</radialGradient>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="{t["muted"]}" fill-opacity=".35"/></pattern>
<clipPath id="card"><rect width="1200" height="460" rx="36"/></clipPath>
<g clip-path="url(#card)">
  <rect width="1200" height="460" fill="{t["bg"]}"/>
  <circle cx="960" cy="150" r="380" fill="url(#sun)" opacity="{t["glow"]}"/>
  <rect x="0" y="330" width="220" height="130" fill="url(#dots)"/>
</g>
<rect x=".5" y=".5" width="1199" height="459" rx="35.5" {stroke(t)}/>
<g class="up" style="animation-delay:.05s">
  <rect x="44" y="52" width="{chip_w:.0f}" height="40" rx="20" fill="{t["surface"]}" {stroke(t)}/>
  <circle class="dot" cx="64" cy="72" r="5" fill="{BRAND2}"/><circle cx="64" cy="72" r="5" fill="{BRAND2}"/>
  <text x="80" y="77.5" font-family="{BODY}" font-weight="600" font-size="16" fill="{t["ink2"]}">{chip}</text>
</g>
<text class="up" style="animation-delay:.15s" x="48" y="142" font-family="{BODY}" font-weight="400" font-size="25" fill="{t["muted"]}">Salom, men</text>
<text class="up" style="animation-delay:.25s" x="44" y="216" font-family="{DISPLAY}" font-weight="800" font-size="84" letter-spacing="-2.5" fill="{t["ink"]}">Sardorxon</text>
<g class="up" style="animation-delay:.35s">
  <rect class="mk" x="40" y="270" width="{name_w + 10:.0f}" height="22" rx="8" fill="{BRAND}"/>
  <text x="44" y="290" font-family="{DISPLAY}" font-weight="800" font-size="84" letter-spacing="-2.5" fill="{t["ink"]}">Valiyev</text>
</g>
<g class="up" style="animation-delay:.5s">
  <circle cx="72" cy="344" r="26" fill="{t["surface"]}" {stroke(t)}/>
  {icon("arrow", 61, 333, 22, t["ink"], 2.2)}
  <rect x="112" y="318" width="464" height="52" rx="26" fill="{t["pill"]}"/>
  {roles}
</g>
<text class="up" style="animation-delay:.6s" x="48" y="416" font-family="{BODY}" font-weight="400" font-size="18" fill="{t["ink2"]}">Zamonaviy, tez va chiroyli veb-saytlar va mobil ilovalar yarataman.</text>
<g class="fl"><image href="{src}" x="{1160 - hw}" y="{455 - hh}" width="{hw}" height="{hh}"/></g>'''
    return svg(1200, 460, body, ["b800", "i400", "i600"], css)


# ---------- section title ----------
def section(n, title, t):
    h = 60
    tw = measure(title, "b700", 34, -0.6)
    w = 64 + 18 + tw + 6
    body = (f'<rect x="0" y="6" width="64" height="48" rx="16" fill="{BRAND}"/>'
            f'<text x="32" y="39" text-anchor="middle" font-family="{DISPLAY}" font-weight="800" font-size="22" fill="{BRAND_INK}">{n:02d}</text>'
            f'<text x="82" y="42" font-family="{DISPLAY}" font-weight="700" font-size="34" letter-spacing="-.6" fill="{t["ink"]}">{esc(title)}</text>')
    return svg(round(w), h, body, ["b700", "b800"])


# ---------- buttons ----------
def button(label, ico, t, primary=False, trailing=False):
    h, pad = 56, 8
    lw = measure(label, "i600", 18)
    w = pad + 40 + 14 + lw + (14 + 22 if trailing else 0) + 22
    fill, ink = (t["pill"], t["pillInk"]) if primary else (t["surface"], t["ink"])
    border = "" if primary else stroke(t)
    body = f'<rect x=".5" y=".5" width="{w - 1:.1f}" height="{h - 1}" rx="{(h - 1) / 2}" fill="{fill}" {border}/>'
    if ico:
        body += f'<circle cx="{pad + 20}" cy="28" r="20" fill="{BRAND}"/>' + icon(ico, pad + 9, 17, 22, BRAND_INK, 2)
        x = pad + 40 + 14
    else:
        x = 24
        w = 24 + lw + (14 + 22 if trailing else 0) + 22
        body = f'<rect x=".5" y=".5" width="{w - 1:.1f}" height="{h - 1}" rx="{(h - 1) / 2}" fill="{fill}" {border}/>'
    body += f'<text x="{x}" y="34" font-family="{BODY}" font-weight="600" font-size="18" fill="{ink}">{esc(label)}</text>'
    if trailing:
        body += icon("arrow", x + lw + 12, 17, 22, ink, 2.2)
    return svg(round(w), h, body, ["i600"])


# ---------- about ----------
def rich_lines(parts, width, size):
    """parts: [(text, bold)] -> lines of [(word, bold)] wrapped by measured width."""
    words = [(wd, b) for txt, b in parts for wd in txt.split()]
    lines, cur, cw = [], [], 0.0
    space = measure(" ", "i400", size)
    for wd, b in words:
        ww = measure(wd, "i600" if b else "i400", size)
        if cur and cw + space + ww > width:
            lines.append(cur)
            cur, cw = [], 0.0
        cw += (space if cur else 0) + ww
        cur.append((wd, b))
    if cur:
        lines.append(cur)
    return lines


def about(t):
    W, P = 1200, 48
    parts = [("Veb va mobil dasturlashda ijodiy, puxta yechimlar yaratishni yaxshi ko'raman.", False),
             ("Next.js, TypeScript va Flutter", True),
             ("bilan ishlayman, foydalanuvchi tajribasi va dizaynga katta e'tibor beraman. Hozir", False),
             ("Tayyorr", True),
             ("ekotizimini quryapman: talabalar marketpleysi, SMM xizmati, o'zbek kinoplatformasi va ularni birlashtiruvchi mobil ilova.", False)]
    size, lh = 24, 38
    lines = rich_lines(parts, W - 2 * P, size)
    y0 = P + 28
    txt = []
    for i, ln in enumerate(lines):
        spans = []
        for j, (wd, b) in enumerate(ln):
            sp = " " if j else ""
            if b:
                spans.append(f'<tspan font-weight="600" fill="{t["ink"]}">{sp}{esc(wd)}</tspan>')
            else:
                spans.append(f'{sp}{esc(wd)}')
        txt.append(f'<text x="{P}" y="{y0 + i * lh}" font-family="{BODY}" font-weight="400" font-size="{size}" fill="{t["ink2"]}" xml:space="preserve">{"".join(spans)}</text>')
    vy = y0 + (len(lines) - 1) * lh + 40
    vals = [("Puxtalik", "Har bir piksel va qator kod o'z o'rnida."),
            ("Tezlik", "Tez yuklanadigan, silliq interfeyslar."),
            ("Estetika", "Ko'zni quvontiradigan, tushunarli dizayn.")]
    gap = 20
    cw = (W - 2 * P - 2 * gap) / 3
    ch = 150
    cards = []
    for i, (h, d) in enumerate(vals):
        bg, ink = t["tints"][i]
        x = P + i * (cw + gap)
        dl = wrap(d, "i400", 19, cw - 56)
        cards.append(
            f'<rect x="{x:.1f}" y="{vy}" width="{cw:.1f}" height="{ch}" rx="24" fill="{bg}"/>'
            f'<circle cx="{x + 40:.1f}" cy="{vy + 44}" r="14" fill="{ink}" fill-opacity=".16"/><circle cx="{x + 40:.1f}" cy="{vy + 44}" r="5" fill="{ink}"/>'
            f'<text x="{x + 66:.1f}" y="{vy + 53}" font-family="{DISPLAY}" font-weight="700" font-size="27" letter-spacing="-.4" fill="{ink}">{h}</text>'
            + "".join(f'<text x="{x + 28:.1f}" y="{vy + 98 + k * 27}" font-family="{BODY}" font-weight="400" font-size="19" fill="{t["ink2"]}">{esc(l)}</text>' for k, l in enumerate(dl)))
    H = vy + ch + P
    body = (f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="32" fill="{t["surface"]}" {stroke(t)}/>'
            + "".join(txt) + "".join(cards))
    return svg(W, H, body, ["b700", "i400", "i600"])


# ---------- tech ----------
def tech(t, skills_svg):
    W, H, P = 1200, 150, 40
    inner = skills_svg.strip()
    iw = W - 2 * P
    ih = iw * 256 / 4456
    inner = inner.replace("<svg ", f'<svg x="{P}" y="{(H - ih) / 2:.1f}" ', 1)
    inner = inner.replace('width="835.5" height="48"', f'width="{iw}" height="{ih:.1f}"', 1)
    body = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="32" fill="{t["surface"]}" {stroke(t)}/>' + inner
    return svg(W, H, body, [])


# ---------- project card ----------
def fit_tags(tags, maxw, size, gap):
    def tw(s):
        return measure(s, "i600", size) + 28
    shown = []
    for i, tag in enumerate(tags):
        rest = len(tags) - i - 1
        need = sum(tw(s) + gap for s in shown) + tw(tag) + (gap + tw(f"+{rest}") if rest else 0)
        if need > maxw:
            return shown, len(tags) - len(shown)
        shown.append(tag)
    return shown, 0


def project(p, t, img):
    slug, title, tag, tags = p
    W, H, P = 600, 590, 18
    bw = W - 2 * P
    bh = bw * 9 / 16
    ty = P + bh + 52
    tsize = 30
    tt = title
    while measure(tt, "b700", tsize, -.4) > bw - 70 and tsize > 22:
        tsize -= 1
    dl = wrap(tag, "i400", 21, bw - 8)
    if len(dl) > 2:
        dl = dl[:2]
        while measure(dl[1] + "…", "i400", 21) > bw - 8:
            dl[1] = dl[1].rsplit(" ", 1)[0]
        dl[1] = dl[1].rstrip(",.:;—– ") + "…"
    shown, more = fit_tags(tags, bw, 17, 8)
    chips, x = [], P
    for i, s in enumerate(shown + ([f"+{more}"] if more else [])):
        bg, ink = t["tints"][i % 5] if not s.startswith("+") else (t["bg2"], t["muted"])
        w = measure(s, "i600", 17) + 28
        chips.append(f'<rect x="{x:.1f}" y="{H - P - 40}" width="{w:.1f}" height="40" rx="20" fill="{bg}"/>'
                     f'<text x="{x + w / 2:.1f}" y="{H - P - 14}" text-anchor="middle" font-family="{BODY}" font-weight="600" font-size="17" fill="{ink}">{esc(s)}</text>')
        x += w + 8
    body = (f'<clipPath id="b"><rect x="{P}" y="{P}" width="{bw}" height="{bh:.1f}" rx="20"/></clipPath>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="32" fill="{t["surface"]}" {stroke(t)}/>'
            f'<image href="{img}" x="{P}" y="{P}" width="{bw}" height="{bh:.1f}" preserveAspectRatio="xMidYMid slice" clip-path="url(#b)"/>'
            f'<text x="{P + 4}" y="{ty}" font-family="{DISPLAY}" font-weight="700" font-size="{tsize}" letter-spacing="-.4" fill="{t["ink"]}">{esc(tt)}</text>'
            f'<circle cx="{W - P - 22}" cy="{ty - 10}" r="22" fill="{BRAND}"/>' + icon("arrow-up", W - P - 32, ty - 20, 20, BRAND_INK, 2.2)
            + "".join(f'<text x="{P + 4}" y="{ty + 44 + k * 31}" font-family="{BODY}" font-weight="400" font-size="21" fill="{t["muted"]}">{esc(l)}</text>' for k, l in enumerate(dl))
            + "".join(chips))
    return svg(W, H, body, ["b700", "i400", "i600"])


# ---------- CTA ----------
def cta(person):
    (pw, ph), src = person
    css = (".fl{animation:fl 5s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-6px)}}"
           ".spin{transform-origin:1110px 30px;animation:sp 40s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}")
    lw = measure("sardorkhon.me", "i600", 19)
    bw = 30 + lw + 12 + 22 + 26
    body = f'''<clipPath id="c"><rect width="1200" height="340" rx="36"/></clipPath>
<g clip-path="url(#c)">
  <rect width="1200" height="340" fill="{BRAND}"/>
  <circle class="spin" cx="1110" cy="30" r="190" stroke="{BRAND_INK}" stroke-opacity=".16" stroke-width="2" stroke-dasharray="2 10" stroke-linecap="round"/>
  <g class="fl"><image href="{src}" x="{1150 - pw}" y="{344 - ph}" width="{pw}" height="{ph}"/></g>
</g>
<text x="64" y="86" font-family="{BODY}" font-weight="600" font-size="16" letter-spacing="2.4" fill="{BRAND_INK}" fill-opacity=".7">KELING BOSHLAYLIK</text>
<text x="60" y="158" font-family="{DISPLAY}" font-weight="800" font-size="58" letter-spacing="-1.6" fill="{BRAND_INK}">Loyihangizni birga</text>
<text x="60" y="220" font-family="{DISPLAY}" font-weight="800" font-size="58" letter-spacing="-1.6" fill="{BRAND_INK}">hayotga tatbiq etaylik</text>
<rect x="64" y="250" width="{bw:.0f}" height="56" rx="28" fill="{BRAND_INK}"/>
<text x="94" y="284" font-family="{BODY}" font-weight="600" font-size="19" fill="#ffffff">sardorkhon.me</text>
{icon("arrow", 94 + lw + 12, 267, 22, BRAND, 2.2)}'''
    return svg(1200, 340, body, ["b800", "i600"], css)


def write(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hero = embed_png("hero.png", 520)
    person = embed_png("cta.png", 300)
    imgs = {p[0]: embed_jpg(os.path.join(ROOT, "assets", "projects", p[0] + ".jpg"), 720) for p in PROJECTS}
    for name, t in THEMES.items():
        write(f"header-{name}.svg", header(t, hero))
        for i, s in enumerate(SECTIONS, 1):
            write(f"h{i}-{name}.svg", section(i, s, t))
        write(f"btn-site-{name}.svg", button("sardorkhon.me", "site", t, primary=True))
        write(f"btn-telegram-{name}.svg", button("Telegram", "telegram", t))
        write(f"btn-kanal-{name}.svg", button("Kanal", "kanal", t))
        write(f"btn-instagram-{name}.svg", button("Instagram", "instagram", t))
        write(f"btn-all-{name}.svg", button("Barcha loyihalar", None, t, trailing=True))
        write(f"about-{name}.svg", about(t))
        with open(os.path.join(ROOT, "assets", f"skills-{name}.svg")) as f:
            write(f"tech-{name}.svg", tech(t, f.read()))
        for p in PROJECTS:
            write(f"p-{p[0]}-{name}.svg", project(p, t, imgs[p[0]]))
    write("cta.svg", cta(person))
    print("ok")
