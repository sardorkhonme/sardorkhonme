#!/usr/bin/env python3
"""Build the profile README and its art from the live sardorkhon.me API.

Everything editable in the site's admin panel (hero, about, skills, featured projects,
social links) is fetched here, rendered as SVG in the site's design system and written
to assets/ui/ plus README.md. Runs in .github/workflows/profile.yml every 12 hours.
    pip install pillow fonttools brotli && python3 scripts/brand.py
If the API is unreachable the script exits non-zero and leaves the old files in place.
"""
import base64, io, json, math, os, re, sys, urllib.request
from PIL import Image, ImageDraw
from kit import ROOT, DISPLAY, BODY, BRAND, BRAND2, BRAND_INK, THEMES, font_css, measure, wrap, esc

SITE = "https://sardorkhon.me"
API = SITE + "/api"
LOC = "uz"
ART = os.path.join(ROOT, "assets", "art")
OUT = os.path.join(ROOT, "assets", "ui")
UA = {"User-Agent": "sardorkhonme-profile-builder"}

ICONS = {  # 24px grid, stroked
    "site": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.9 5.5 3.9 9s-1.3 6.5-3.9 9c-2.6-2.5-3.9-5.5-3.9-9S9.4 5.5 12 3z"/>',
    "telegram": '<path d="M21.2 4.2 2.9 11.3c-.8.3-.8 1.4 0 1.7l4.6 1.6 1.8 5.6c.2.7 1.1.9 1.6.4l2.6-2.5 4.8 3.5c.6.4 1.4.1 1.6-.6L22.6 5.6c.2-.9-.6-1.7-1.4-1.4z"/><path d="m7.5 14.6 10-7.1-7.6 8.6"/>',
    "kanal": '<path d="M4 10v4a1 1 0 0 0 1 1h2l6 4.5V4.5L7 9H5a1 1 0 0 0-1 1z"/><path d="M17 8.5a5 5 0 0 1 0 7M19.5 6a8.5 8.5 0 0 1 0 12"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/>',
    "github": '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6zM2 9h4v12H2z"/><circle cx="4" cy="4" r="2"/>',
    "youtube": '<rect x="2.5" y="5" width="19" height="14" rx="4"/><path d="m10 9 5 3-5 3z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
    "phone": '<path d="M5 4h3.5l1.8 4.5-2.3 1.4a11 11 0 0 0 6.1 6.1l1.4-2.3L20 15.5V19a1.5 1.5 0 0 1-1.6 1.5A16.5 16.5 0 0 1 3.5 5.6 1.5 1.5 0 0 1 5 4z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-up": '<path d="M7 17 17 7M8 7h9v9"/>',
}
SOCIAL = {  # platform -> (label, icon)
    "telegram": ("Telegram", "telegram"), "telegram_channel": ("Kanal", "kanal"), "instagram": ("Instagram", "instagram"),
    "github": ("GitHub", "github"), "facebook": ("Facebook", "facebook"), "linkedin": ("LinkedIn", "linkedin"),
    "youtube": ("YouTube", "youtube"),
}
SKILLICONS = set("""
ableton activitypub actix adonis aftereffects aiscript alpinejs anaconda androidstudio angular ansible apollo
apple appwrite arch arduino astro atom audition autocad aws azul azure babel bash bevy bitbucket blender
bootstrap bsd bun c cassandra clion clojure cloudflare cmake codepen coffeescript cpp crystal cs css cypress
d3 dart debian deno devto discord discordbots discordjs django docker dotnet dynamodb eclipse elasticsearch
electron elixir elysia emacs ember emotion expressjs fastapi fediverse figma firebase flask flutter forth
fortran gamemakerstudio gatsby gcp gherkin git github githubactions gitlab gmail godot golang gradle grafana
graphql gtk gulp haskell haxe haxeflixel heroku hibernate html htmx idea illustrator instagram ipfs java
javascript jenkins jest jquery julia kafka kali kotlin ktor kubernetes laravel latex less linkedin linux lit
lua markdown mastodon materialui matlab maven mint misskey mongodb mysql neovim nestjs netlify nextjs nginx
nim nix nodejs notion npm nuxtjs obsidian ocaml octave opencv openshift openstack p5js perl photoshop php
phpstorm pinia pkl plan9 planetscale pnpm postgresql postman powershell premiere prisma processing prometheus
pug pycharm python pytorch qt r rabbitmq rails raspberrypi react reactivex redhat redis redux regex remix
replit rider robloxstudio rocket rollupjs ros ruby rust sass scala scikitlearn selenium sentry sequelize
sketchup solidity solidjs spotify spring sqlite stackoverflow styledcomponents sublime supabase svelte svg
swift symfony tailwindcss tauri tensorflow terraform threejs twitter typescript ubuntu unity unrealengine v
vala vercel verilog vim visualstudio vite vitest vscode vscodium vuejs vuetify webassembly webflow webpack
webstorm windicss windows wordpress workers xd yarn yew zig
""".split())
TECH_ALIASES = {  # normalised name -> skillicons id
    "ts": "typescript", "js": "javascript", "next": "nextjs", "node": "nodejs", "express": "expressjs",
    "tailwind": "tailwindcss", "postgres": "postgresql", "mongo": "mongodb", "py": "python", "go": "golang",
    "vue": "vuejs", "nuxt": "nuxtjs", "nest": "nestjs", "three": "threejs", "c#": "cs", "csharp": "cs", "c++": "cpp",
    "html5": "html", "css3": "css", "scss": "sass", "reactnative": "react", "mui": "materialui", "k8s": "kubernetes",
    "githubactions": "githubactions", "net": "dotnet", ".net": "dotnet", "rn": "react", "gcp": "gcp", "googlecloud": "gcp",
}
DEFAULT_TECH = ["TypeScript", "JavaScript", "Next.js", "React", "Tailwind CSS", "Node.js", "Prisma", "PostgreSQL",
                "Flutter", "Dart", "Figma", "Git", "Docker", "Vercel", "Linux"]  # same default as the admin panel


def tech_id(name):
    """'Next.js 15' -> 'nextjs', 'Tailwind CSS' -> 'tailwindcss'; None when skillicons has no such icon."""
    n = re.sub(r"\s*v?\d+(\.\d+)*$", "", name.strip().lower())
    for cand in (n, n.replace(" ", ""), re.sub(r"[\s.\-_&/]", "", n), re.sub(r"[\s.\-_&/]|js$", "", n)):
        cand = TECH_ALIASES.get(cand, cand)
        if cand in SKILLICONS:
            return cand
    return None


SECTIONS = ["Men haqimda", "Ko'nikmalar", "Men qilgan ishlar", "GitHub'dagi faolligim", "Keling, gaplashamiz"]


# ---------- data ----------
def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if raw else json.loads(data)


def pick(obj, key=None, default=""):
    """Localised value: obj[LOC][key] (or obj[LOC]) falling back to en."""
    if not isinstance(obj, dict):
        return default
    for loc in (LOC, "en"):
        v = obj.get(loc)
        if key is not None:
            v = v.get(key) if isinstance(v, dict) else None
        if v:
            return v
    return default


def fetch():
    return dict(content=get(API + "/content"), skills=get(API + "/skills"),
                projects=get(API + "/projects/featured"), social=get(API + "/social-links"))


def webp_uri(im, quality=80):
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def remote_image(url, width, mode="RGB"):
    try:
        im = Image.open(io.BytesIO(get(url, raw=True))).convert(mode)
    except Exception as e:  # a broken image must not break the whole profile
        print("image failed:", url, e, file=sys.stderr)
        return None
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im


def local_art(name, width):
    im = Image.open(os.path.join(ART, name)).convert("RGBA")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im.size, webp_uri(im, 82)


# ---------- primitives ----------
def icon(name, x, y, size, color, sw=2):
    s = size / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})" fill="none" stroke="{color}" color="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def svg(w, h, body, fonts, extra_css=""):
    w, h = round(w), round(h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">'
            f'<defs><style>{font_css(*fonts)}{extra_css}</style></defs>{body}</svg>\n')


def stroke(t):
    return f'stroke="{t["line"]}" stroke-opacity="{t["lineop"]}"'


def card(w, h, t, rx=32):
    return f'<rect x=".5" y=".5" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="{rx}" fill="{t["surface"]}" {stroke(t)}/>'


def clamp_lines(text, key, size, width, n):
    lines = wrap(text, key, size, width)
    if len(lines) <= n:
        return lines
    lines = lines[:n]
    while lines[-1] and measure(lines[-1] + "…", key, size) > width:
        lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
    lines[-1] = lines[-1].rstrip(",.:;—– ") + "…"
    return lines


def fit_size(text, key, size, width, minimum, spacing=0.0):
    while size > minimum and measure(text, key, size, spacing) > width:
        size -= 1
    return size


# ---------- header ----------
def header(t, hero_art, hero):
    (hw, hh), src = hero_art
    roles = [r.strip() for r in pick(hero, "role").split(",") if r.strip()] or ["Dasturchi"]
    name = pick(hero, "name", "Sardorxon Valiyev").split()
    first, last = name[0], " ".join(name[1:])
    eyebrow = pick(hero, "eyebrow", "Salom, men")
    text = pick(hero, "text")
    n, step = len(roles), 2.6
    total = step * n
    nsize = min(fit_size(first, "b800", 84, 560, 48, -2.5), fit_size(last or first, "b800", 84, 560, 48, -2.5))
    rsize = fit_size(max(roles, key=lambda r: measure(r, "i600", 23)), "i600", 23, 430, 15)
    tsz = 18
    while tsz > 15 and len(wrap(text, "i400", tsz, 580)) > 2:
        tsz -= 1
    tl = clamp_lines(text, "i400", tsz, 580, 2)
    lift = 41 + 14 * (len(tl) - 1)  # centre the block vertically in the 460px card
    y = lambda v: v - lift
    pill = "".join(
        f'<text class="r" x="344" y="{y(352)}" text-anchor="middle" font-family="{BODY}" font-weight="600" font-size="{rsize}" '
        f'fill="{t["pillInk"]}" style="animation-delay:{i * step:.1f}s">{esc(r)}</text>' for i, r in enumerate(roles))
    last_w = measure(last or first, "b800", nsize, -2.5)
    css = (".up{opacity:0;animation:up .9s cubic-bezier(.16,1,.3,1) forwards}"
           "@keyframes up{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}"
           ".mk{transform-origin:40px 0;transform:scaleX(0);animation:mk 1s cubic-bezier(.16,1,.3,1) .9s forwards}"
           "@keyframes mk{to{transform:scaleX(1)}}"
           f".r{{opacity:0;animation:role {total:.1f}s infinite}}"
           f"@keyframes role{{0%{{opacity:0;transform:translateY(10px)}}2%,{100 / n - 3:.1f}%{{opacity:1;transform:none}}{100 / n:.1f}%,100%{{opacity:0;transform:translateY(-10px)}}}}"
           ".fl{animation:fl 6s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-10px)}}"
           "")
    if n == 1:
        css += ".r{animation:none;opacity:1}"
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
<text class="up" style="animation-delay:.15s" x="48" y="{y(142)}" font-family="{BODY}" font-weight="400" font-size="25" fill="{t["muted"]}">{esc(eyebrow)}</text>
<text class="up" style="animation-delay:.25s" x="44" y="{y(216)}" font-family="{DISPLAY}" font-weight="800" font-size="{nsize}" letter-spacing="-2.5" fill="{t["ink"]}">{esc(first)}</text>
<g class="up" style="animation-delay:.35s">
  <rect class="mk" x="40" y="{y(270)}" width="{last_w + 10:.0f}" height="22" rx="8" fill="{BRAND}"/>
  <text x="44" y="{y(290)}" font-family="{DISPLAY}" font-weight="800" font-size="{nsize}" letter-spacing="-2.5" fill="{t["ink"]}">{esc(last)}</text>
</g>
<g class="up" style="animation-delay:.5s">
  <circle cx="72" cy="{y(344)}" r="26" fill="{t["surface"]}" {stroke(t)}/>
  {icon("arrow", 61, y(333), 22, t["ink"], 2.2)}
  <rect x="112" y="{y(318)}" width="464" height="52" rx="26" fill="{t["pill"]}"/>
  {pill}
</g>
''' + "".join(f'<text class="up" style="animation-delay:.6s" x="48" y="{y(416) + k * 27}" font-family="{BODY}" font-weight="400" font-size="{tsz}" fill="{t["ink2"]}">{esc(l)}</text>' for k, l in enumerate(tl)) + f'''
<g class="fl"><image href="{src}" x="{1160 - hw}" y="{455 - hh}" width="{hw}" height="{hh}"/></g>'''
    return svg(1200, 460, body, ["b800", "i400", "i600"], css)


# ---------- section title ----------
def section(n, title, t):
    tw = measure(title, "b700", 34, -0.6)
    body = (f'<rect x="0" y="6" width="64" height="48" rx="16" fill="{BRAND}"/>'
            f'<text x="32" y="39" text-anchor="middle" font-family="{DISPLAY}" font-weight="800" font-size="22" fill="{BRAND_INK}">{n:02d}</text>'
            f'<text x="82" y="42" font-family="{DISPLAY}" font-weight="700" font-size="34" letter-spacing="-.6" fill="{t["ink"]}">{esc(title)}</text>')
    return svg(64 + 18 + tw + 6, 60, body, ["b700", "b800"])


# ---------- buttons ----------
def button(label, ico, t, primary=False, trailing=False):
    h = 56
    lw = measure(label, "i600", 18)
    x = 62 if ico else 24
    w = x + lw + (36 if trailing else 0) + 22
    fill, ink = (t["pill"], t["pillInk"]) if primary else (t["surface"], t["ink"])
    body = f'<rect x=".5" y=".5" width="{w - 1:.1f}" height="{h - 1}" rx="27.5" fill="{fill}" {"" if primary else stroke(t)}/>'
    if ico:
        body += f'<circle cx="28" cy="28" r="20" fill="{BRAND}"/>' + icon(ico, 17, 17, 22, BRAND_INK, 2)
    body += f'<text x="{x}" y="34" font-family="{BODY}" font-weight="600" font-size="18" fill="{ink}">{esc(label)}</text>'
    if trailing:
        body += icon("arrow", x + lw + 12, 17, 22, ink, 2.2)
    return svg(w, h, body, ["i600"])


# ---------- about ----------
def about(t, content, hero, photo):
    W, P = 1200, 48
    ab = content.get("about") or {}
    name = pick(hero, "name", "Sardorxon Valiyev")
    sub = pick(ab, "subtitle", "Frontend & Flutter")
    paras = [p for p in (pick(ab, "paragraph1"), pick(ab, "paragraph2")) if p]
    A = 112
    body = []
    if photo:
        body.append(f'<clipPath id="av"><circle cx="{P + A / 2}" cy="{P + A / 2}" r="{A / 2}"/></clipPath>'
                    f'<circle cx="{P + A / 2}" cy="{P + A / 2}" r="{A / 2 + 5}" fill="{BRAND}"/>'
                    f'<rect x="{P}" y="{P}" width="{A}" height="{A}" fill="{t["bg2"]}" clip-path="url(#av)"/>'
                    f'<image href="{photo}" x="{P}" y="{P}" width="{A}" height="{A}" preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"/>')
    else:
        initials = "".join(w[0] for w in name.split()[:2]).upper()
        body.append(f'<circle cx="{P + A / 2}" cy="{P + A / 2}" r="{A / 2}" fill="{BRAND}"/>'
                    f'<text x="{P + A / 2}" y="{P + A / 2 + 14}" text-anchor="middle" font-family="{DISPLAY}" font-weight="800" font-size="40" fill="{BRAND_INK}">{esc(initials)}</text>')
    nx = P + A + 32
    body.append(f'<text x="{nx}" y="{P + 50}" font-family="{DISPLAY}" font-weight="700" font-size="40" letter-spacing="-.8" fill="{t["ink"]}">{esc(name)}</text>')
    bg, ink = t["tints"][0]
    sw = measure(sub, "i600", 18) + 36
    body.append(f'<rect x="{nx}" y="{P + 70}" width="{sw:.1f}" height="38" rx="19" fill="{bg}"/>'
                f'<text x="{nx + 18}" y="{P + 95}" font-family="{BODY}" font-weight="600" font-size="18" fill="{ink}">{esc(sub)}</text>')
    y = P + A + 56
    size, lh = 23, 37
    for p in paras:
        for line in wrap(p, "i400", size, W - 2 * P):
            body.append(f'<text x="{P}" y="{y}" font-family="{BODY}" font-weight="400" font-size="{size}" fill="{t["ink2"]}">{esc(line)}</text>')
            y += lh
        y += 14
    H = y - 14 - lh + P + 12
    return svg(W, H, card(W, H, t) + "".join(body), ["b700", "b800", "i400", "i600"])


# ---------- skills ----------
def skills(t, items):
    W, P, gap, cols = 1200, 32, 18, 3
    cw = (W - 2 * P - (cols - 1) * gap) / cols
    ch = 128
    rows = math.ceil(len(items) / cols)
    H = P * 2 + rows * ch + (rows - 1) * gap
    body = [card(W, H, t)]
    for i, (name, pct, img) in enumerate(items):
        r, c = divmod(i, cols)
        x, y = P + c * (cw + gap), P + r * (ch + gap)
        bg, ink = t["tints"][i % 5]
        body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="24" fill="{bg}"/>')
        ix, iy, isz = x + 22, y + (ch - 72) / 2, 72
        body.append(f'<rect x="{ix:.1f}" y="{iy:.1f}" width="{isz}" height="{isz}" rx="20" fill="{t["surface"]}"/>')
        if img:
            body.append(f'<image href="{img}" x="{ix + 10:.1f}" y="{iy + 10:.1f}" width="{isz - 20}" height="{isz - 20}" preserveAspectRatio="xMidYMid meet"/>')
        tx = ix + isz + 18
        tw = x + cw - 22 - tx
        ns = fit_size(name, "b700", 24, tw - 64, 16, -.3)
        body.append(f'<text x="{tx:.1f}" y="{y + 56}" font-family="{DISPLAY}" font-weight="700" font-size="{ns}" letter-spacing="-.3" fill="{t["ink"]}">{esc(name)}</text>'
                    f'<text x="{x + cw - 22:.1f}" y="{y + 56}" text-anchor="end" font-family="{DISPLAY}" font-weight="700" font-size="22" fill="{ink}">{pct}%</text>'
                    f'<rect x="{tx:.1f}" y="{y + 76}" width="{tw:.1f}" height="10" rx="5" fill="{ink}" fill-opacity=".15"/>'
                    f'<rect x="{tx:.1f}" y="{y + 76}" width="{max(tw * pct / 100, 10):.1f}" height="10" rx="5" fill="{ink}"/>')
    return svg(W, H, "".join(body), ["b700"])


def tech(t, raw):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', raw)
    vw, vh = float(m.group(1)), float(m.group(2))
    W, P = 1200, 40
    iw = min(W - 2 * P, vw / vh * 64)
    ih = iw * vh / vw
    H = ih + 2 * P
    inner = re.sub(r'<svg width="[\d.]+" height="[\d.]+"', f'<svg x="{(W - iw) / 2:.1f}" y="{P}" width="{iw:.1f}" height="{ih:.1f}"', raw.strip(), count=1)
    return svg(W, H, card(W, H, t) + inner, [])


# ---------- project card ----------
def fit_tags(tags, maxw, size, gap):
    tw = lambda s: measure(s, "i600", size) + 28
    shown = []
    for i, tag in enumerate(tags):
        rest = len(tags) - i - 1
        need = sum(tw(s) + gap for s in shown) + tw(tag) + (gap + tw(f"+{rest}") if rest else 0)
        if need > maxw:
            return shown, len(tags) - len(shown)
        shown.append(tag)
    return shown, 0


def project(t, title, tagline, tags, img):
    W, H, P = 600, 590, 18
    bw = W - 2 * P
    bh = bw * 9 / 16
    ty = P + bh + 52
    tsize = fit_size(title, "b700", 30, bw - 70, 20, -.4)
    if measure(title, "b700", tsize, -.4) > bw - 70:
        title = clamp_lines(title, "b700", tsize, bw - 70, 1)[0]
    dl = clamp_lines(tagline, "i400", 21, bw - 8, 2)
    shown, more = fit_tags(tags, bw, 17, 8)
    chips, x = [], P
    for i, s in enumerate(shown + ([f"+{more}"] if more else [])):
        bg, ink = (t["bg2"], t["muted"]) if s.startswith("+") and more else t["tints"][i % 5]
        w = measure(s, "i600", 17) + 28
        chips.append(f'<rect x="{x:.1f}" y="{H - P - 40}" width="{w:.1f}" height="40" rx="20" fill="{bg}"/>'
                     f'<text x="{x + w / 2:.1f}" y="{H - P - 14}" text-anchor="middle" font-family="{BODY}" font-weight="600" font-size="17" fill="{ink}">{esc(s)}</text>')
        x += w + 8
    banner = (f'<image href="{img}" x="{P}" y="{P}" width="{bw}" height="{bh:.1f}" preserveAspectRatio="xMidYMid slice" clip-path="url(#b)"/>'
              if img else f'<rect x="{P}" y="{P}" width="{bw}" height="{bh:.1f}" rx="20" fill="{t["tints"][0][0]}"/>')
    body = (f'<clipPath id="b"><rect x="{P}" y="{P}" width="{bw}" height="{bh:.1f}" rx="20"/></clipPath>'
            + card(W, H, t) + f'<rect x="{P}" y="{P}" width="{bw}" height="{bh:.1f}" rx="20" fill="{t["bg2"]}"/>' + banner
            + f'<text x="{P + 4}" y="{ty}" font-family="{DISPLAY}" font-weight="700" font-size="{tsize}" letter-spacing="-.4" fill="{t["ink"]}">{esc(title)}</text>'
            + f'<circle cx="{W - P - 22}" cy="{ty - 10}" r="22" fill="{BRAND}"/>' + icon("arrow-up", W - P - 32, ty - 20, 20, BRAND_INK, 2.2)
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


# ---------- README ----------
def pic(name, alt, attrs='width="100%"'):
    alt = esc(alt).replace('"', "&quot;")
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/ui/{name}-dark.svg" />'
            f'<img src="./assets/ui/{name}-light.svg" {attrs} alt="{alt}" /></picture>')


def readme(buttons, projects, has_tech):
    a = lambda url, inner: f'<a href="{url}">{inner}</a>'
    btns = "&nbsp;".join(a(u, pic(n, l, 'height="44"')) for u, n, l in buttons)
    h = lambda i: f'<p>{pic(f"h{i}", f"{i:02d} {SECTIONS[i - 1]}", chr(104) + chr(101) + "ight=\"40\"")}</p>'
    rows = []
    for i in range(0, len(projects), 2):
        pair = projects[i:i + 2]
        cells = [a(f"{SITE}/uz/project/{slug}", pic(f"p-{slug}", title, 'width="49%"')) for slug, title in pair]
        rows.append(f'<p align="center">{"&nbsp;".join(cells)}</p>')
    tech = f'\n\n{pic("tech", "Texnologiyalar")}' if has_tech else ""
    return f'''<!-- Bu fayl scripts/brand.py tomonidan sardorkhon.me ma'lumotlaridan avtomatik yaratiladi. Qo'lda tahrirlamang. -->
<div align="center">

{a(SITE, pic("header", "Sardorxon Valiyev — dasturchi va dizayner"))}

<p>{btns}</p>

</div>

<br/>

{h(1)}

{a(SITE + "/uz/#about", pic("about", "Men haqimda"))}

<br/>

{h(2)}

{pic("skills", "Ko'nikmalar")}{tech}

<br/>

{h(3)}

{chr(10).join(rows)}

<p align="right">{a(SITE + "/uz/projects", pic("btn-all", "Barcha loyihalar", 'height="44"'))}</p>

{h(4)}

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg" />
  <img src="./assets/stats-light.svg" width="100%" alt="GitHub statistika" />
</picture>

<br/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/activity-dark.svg" />
  <img src="./assets/activity-light.svg" width="100%" alt="Oxirgi 31 kunlik faollik" />
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sardorkhonme/sardorkhonme/output/snake-dark.svg" />
  <img alt="Commitlar ilon bilan" src="https://raw.githubusercontent.com/sardorkhonme/sardorkhonme/output/snake-light.svg" width="100%" />
</picture>

<br/>

{h(5)}

{a(SITE + "/uz/#contact", '<img src="./assets/ui/cta.svg" width="100%" alt="Loyihangizni birga hayotga tatbiq etaylik" />')}

<div align="center">

<p>{btns}</p>

<sub>© {__import__("datetime").date.today().year} Sardorxon Valiyev</sub>

</div>
'''


def main():
    data = fetch()
    content, hero = data["content"], data["content"].get("hero") or {}
    hero_art, person = local_art("hero.png", 520), local_art("cta.png", 300)

    photo_url = (content.get("about") or {}).get("photo_url")
    photo = None
    if photo_url:
        im = remote_image(photo_url, 1000, "RGB")
        if im:
            s = min(im.size)
            im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((224, 224), Image.LANCZOS)
            photo = webp_uri(im, 85)

    skill_items = []
    for s in sorted(data["skills"], key=lambda s: s.get("order_index", 0)):
        im = remote_image(s["image_url"], 104, "RGBA") if s.get("image_url") else None
        skill_items.append((pick(s.get("name"), None, "?"), int(s.get("percent") or 0), webp_uri(im, 90) if im else None))

    projects = []
    for p in data["projects"]:
        im = remote_image(p["image_url"], 720) if p.get("image_url") else None
        projects.append(dict(slug=p["slug"], title=pick(p.get("title"), None, p["slug"]),
                             tagline=pick(p.get("tagline")), tags=p.get("tags") or [], img=webp_uri(im) if im else None))

    names = (content.get("tech") or {}).get("items")
    tech_ids = []
    for nm in names if isinstance(names, list) else DEFAULT_TECH:
        sid = tech_id(str(nm))
        if sid and sid not in tech_ids:
            tech_ids.append(sid)

    tech_raw = {tn: get(f"https://skillicons.dev/icons?i={','.join(tech_ids)}&theme={tn}&perline={len(tech_ids)}", raw=True).decode()
                for tn in THEMES} if tech_ids else {}

    buttons = [(SITE, "btn-site", "sardorkhon.me", "sardorkhon.me", "site", True)]
    for s in sorted(data["social"], key=lambda s: s.get("order_index", 0)):
        url, plat = (s.get("url") or "").strip(), s.get("platform")
        if plat in SOCIAL and url.startswith("http"):
            label, ico = SOCIAL[plat]
            buttons.append((url, f"btn-{plat}", label, label, ico, False))
    contact = content.get("contact") or {}
    email, phone = (contact.get("email") or "").strip(), (contact.get("phone") or "").strip()
    if "@" in email:
        buttons.append(("mailto:" + email, "btn-email", email, "Email", "mail", False))
    if phone:  # GitHub strips tel: links, so the button opens the site's contact section
        buttons.append((SITE + "/uz/#contact", "btn-phone", phone, "Telefon", "phone", False))

    files = {}  # render everything first; touch the disk only once nothing can fail
    w = files.__setitem__
    for tn, t in THEMES.items():
        w(f"header-{tn}.svg", header(t, hero_art, hero))
        for i, s in enumerate(SECTIONS, 1):
            w(f"h{i}-{tn}.svg", section(i, s, t))
        for _, name, label, _, ico, primary in buttons:
            w(f"{name}-{tn}.svg", button(label, ico, t, primary=primary))
        w(f"btn-all-{tn}.svg", button("Barcha loyihalar", None, t, trailing=True))
        w(f"about-{tn}.svg", about(t, content, hero, photo))
        w(f"skills-{tn}.svg", skills(t, skill_items))
        if tech_ids:
            w(f"tech-{tn}.svg", tech(t, tech_raw[tn]))
        for p in projects:
            w(f"p-{p['slug']}-{tn}.svg", project(t, p["title"], p["tagline"], p["tags"], p["img"]))
    w("cta.svg", cta(person))
    md = readme([(u, n, alt) for u, n, _, alt, *_ in buttons], [(p["slug"], p["title"]) for p in projects], bool(tech_ids))

    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):  # drop files of removed projects/socials
        if f not in files:
            os.remove(os.path.join(OUT, f))
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w") as f:
            f.write(content)
    with open(os.path.join(ROOT, "README.md"), "w") as f:
        f.write(md)
    print(f"ok: {len(projects)} projects, {len(skill_items)} skills, {len(buttons)} buttons, tech={tech_ids}")


if __name__ == "__main__":
    main()
