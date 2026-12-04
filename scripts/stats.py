#!/usr/bin/env python3
"""Generate brand-coloured GitHub stats cards (assets/stats.svg, assets/activity.svg).

Usage: GH_TOKEN=... python3 scripts/stats.py <username>
"""
import json, os, sys, urllib.request, datetime as dt
from collections import Counter
from html import escape

USER = sys.argv[1] if len(sys.argv) > 1 else "sardorkhonme"
TOKEN = os.environ["GH_TOKEN"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

FONT = "'Segoe UI',-apple-system,Inter,Helvetica,Arial,sans-serif"
MONO = "'SF Mono',Menlo,Consolas,monospace"
LANG_COLORS = ["#6366f1", "#8b5cf6", "#a855f7", "#c026d3", "#d946ef", "#ec4899", "#818cf8", "#52525b"]


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]


def fetch():
    q = """
    query($login:String!, $cursor:String) {
      user(login:$login) {
        createdAt
        followers { totalCount }
        pullRequests { totalCount }
        contributionsCollection {
          totalCommitContributions restrictedContributionsCount
          contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
        }
        repositories(first:100, after:$cursor, ownerAffiliations:OWNER, isFork:false) {
          totalCount
          pageInfo { hasNextPage endCursor }
          nodes { stargazerCount languages(first:10, orderBy:{field:SIZE, direction:DESC}) { edges { size node { name } } } }
        }
      }
    }"""
    cursor, repos, user = None, [], None
    while True:
        d = gql(q, login=USER, cursor=cursor)["user"]
        user = user or d
        repos += d["repositories"]["nodes"]
        if not d["repositories"]["pageInfo"]["hasNextPage"]:
            break
        cursor = d["repositories"]["pageInfo"]["endCursor"]
    return user, repos


def stats_svg(user, repos):
    cc = user["contributionsCollection"]
    langs = Counter()
    # each repo has equal weight, so one repo with vendored libraries can't dominate
    skip = {"Cython", "C", "C++", "Makefile", "CMake", "Batchfile", "PowerShell", "Objective-C"}
    for r in repos:
        edges = [e for e in r["languages"]["edges"] if e["node"]["name"] not in skip]
        size = sum(e["size"] for e in edges)
        for e in edges:
            langs[e["node"]["name"]] += e["size"] / size
    total = sum(langs.values()) or 1
    top = langs.most_common(6)
    rest = total - sum(s for _, s in top)
    if rest > 0:
        top.append(("Boshqa", rest))

    nums = [
        ("Yillik hissa", cc["contributionCalendar"]["totalContributions"]),
        ("Commitlar", cc["totalCommitContributions"] + cc["restrictedContributionsCount"]),
        ("Repolar", user["repositories"]["totalCount"]),
        ("Pull request", user["pullRequests"]["totalCount"]),
        ("Tillar", len(langs)),
        ("GitHub'da", f"{dt.date.today().year - int(user['createdAt'][:4]) or 1}+ yil"),
    ]

    W, H = 1200, 300
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">',
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#818cf8"/>'
         '<stop offset="55%" stop-color="#a78bfa"/><stop offset="100%" stop-color="#e879f9"/></linearGradient>'
         '<clipPath id="bar"><rect x="640" y="118" width="512" height="14" rx="7"/></clipPath>'
         '<style>.n{opacity:0;animation:in .7s cubic-bezier(.2,.8,.2,1) forwards}'
         '@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}'
         '.grow{transform-origin:640px 0;transform:scaleX(0);animation:grow 1.4s cubic-bezier(.2,.8,.2,1) .3s forwards}'
         '@keyframes grow{to{transform:scaleX(1)}}</style></defs>',
         f'<rect width="{W}" height="{H}" rx="28" fill="#0a0a0f"/>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" stroke="#fff" stroke-opacity=".08"/>',
         f'<text x="48" y="62" font-family="{FONT}" font-weight="800" font-size="26" fill="url(#g)">GitHub statistikam</text>',
         f'<text x="640" y="62" font-family="{FONT}" font-weight="800" font-size="26" fill="url(#g)">Ko\'p ishlatadigan tillarim</text>',
         '<path d="M600 48V252" stroke="#fff" stroke-opacity=".07"/>']

    for i, (label, val) in enumerate(nums):
        col, row = i % 3, i // 3
        x, y = 48 + col * 180, 100 + row * 92
        o.append(f'<g class="n" style="animation-delay:{.1 + i * .08:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="164" height="78" rx="18" fill="#13131a" stroke="#fff" stroke-opacity=".06"/>'
                 f'<text x="{x + 18}" y="{y + 42}" font-family="{FONT}" font-weight="800" font-size="28" fill="#fafafa">{escape(str(val))}</text>'
                 f'<text x="{x + 18}" y="{y + 64}" font-family="{MONO}" font-weight="600" font-size="12" fill="#a78bfa">{escape(label.upper())}</text></g>')

    o.append('<g clip-path="url(#bar)"><g class="grow">')
    x = 640.0
    for i, (name, size) in enumerate(top):
        w = 512 * size / total
        o.append(f'<rect x="{x:.1f}" y="118" width="{w + .5:.1f}" height="14" fill="{LANG_COLORS[i]}"/>')
        x += w
    o.append('</g></g>')
    for i, (name, size) in enumerate(top):
        col, row = i % 2, i // 2
        lx, ly = 640 + col * 260, 172 + row * 30
        o.append(f'<g class="n" style="animation-delay:{.25 + i * .04:.2f}s"><circle cx="{lx + 6}" cy="{ly - 5}" r="6" fill="{LANG_COLORS[i]}"/>'
                 f'<text x="{lx + 22}" y="{ly}" font-family="{FONT}" font-weight="600" font-size="16" fill="#e4e4e7">{escape(name)}</text>'
                 f'<text x="{lx + 230}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="14" fill="#71717a">{100 * size / total:.1f}%</text></g>')
    o.append('</svg>')
    return "\n".join(o)


def activity_svg(user):
    days = [d for w in user["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    days = days[-31:]
    vals = [d["contributionCount"] for d in days]
    W, H, L, R, T, B = 1200, 320, 64, 40, 96, 56
    mx = max(max(vals), 4)
    pw, ph = W - L - R, H - T - B
    pts = [(L + i * pw / (len(vals) - 1), T + ph - v / mx * ph) for i, v in enumerate(vals)]

    def smooth(points):
        d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            cx = (x0 + x1) / 2
            d += f" C{cx:.1f} {y0:.1f} {cx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"
        return d

    line = smooth(pts)
    area = line + f" L{pts[-1][0]:.1f} {T + ph} L{pts[0][0]:.1f} {T + ph} Z"
    total = sum(vals)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">',
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#818cf8"/>'
         '<stop offset="55%" stop-color="#a78bfa"/><stop offset="100%" stop-color="#e879f9"/></linearGradient>'
         f'<linearGradient id="a" x1="0" y1="{T}" x2="0" y2="{T + ph}" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#8b5cf6" stop-opacity=".45"/>'
         '<stop offset="100%" stop-color="#6366f1" stop-opacity="0"/></linearGradient>'
         f'<linearGradient id="l" x1="{L}" y1="0" x2="{W - R}" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6366f1"/>'
         '<stop offset="100%" stop-color="#e879f9"/></linearGradient>'
         '<style>.draw{stroke-dasharray:3000;stroke-dashoffset:3000;animation:draw 2.2s cubic-bezier(.4,0,.2,1) forwards}'
         '@keyframes draw{to{stroke-dashoffset:0}}.fade{opacity:0;animation:fade 1s ease 1.2s forwards}@keyframes fade{to{opacity:1}}'
         '.p{animation:p 2.4s ease-in-out infinite}@keyframes p{0%,100%{opacity:.4}50%{opacity:1}}</style></defs>',
         f'<rect width="{W}" height="{H}" rx="28" fill="#0a0a0f"/>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" stroke="#fff" stroke-opacity=".08"/>',
         f'<text x="48" y="58" font-family="{FONT}" font-weight="800" font-size="26" fill="url(#g)">Oxirgi 31 kun</text>',
         f'<text x="{W - 48}" y="58" text-anchor="end" font-family="{MONO}" font-weight="600" font-size="15" fill="#a1a1aa">{total} ta hissa · eng ko\'pi {max(vals)}/kun</text>']
    for k in range(5):
        y = T + ph * k / 4
        o.append(f'<path d="M{L} {y:.1f}H{W - R}" stroke="#fff" stroke-opacity=".05"/>'
                 f'<text x="{L - 14}" y="{y + 4:.1f}" text-anchor="end" font-family="{MONO}" font-size="11" fill="#52525b">{round(mx * (4 - k) / 4)}</text>')
    for i, d in enumerate(days):
        if i % 5 == 0 or i == len(days) - 1:
            dd = dt.date.fromisoformat(d["date"])
            o.append(f'<text x="{pts[i][0]:.1f}" y="{H - 24}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#52525b">{dd.day:02d}.{dd.month:02d}</text>')
    o.append(f'<path class="fade" d="{area}" fill="url(#a)"/>')
    o.append(f'<path class="draw" d="{line}" stroke="url(#l)" stroke-width="3" stroke-linecap="round"/>')
    for (x, y), v in zip(pts, vals):
        if v:
            o.append(f'<circle class="fade" cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#0a0a0f" stroke="#e879f9" stroke-width="2"/>')
    x, y = pts[-1]
    o.append(f'<circle class="p" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#e879f9" fill-opacity=".35"/>')
    o.append('</svg>')
    return "\n".join(o)


if __name__ == "__main__":
    user, repos = fetch()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "stats.svg"), "w").write(stats_svg(user, repos))
    open(os.path.join(OUT, "activity.svg"), "w").write(activity_svg(user))
    print("ok")
