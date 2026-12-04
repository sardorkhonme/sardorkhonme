#!/usr/bin/env python3
"""Generate GitHub stats cards in the sardorkhon.me palette, one per README language:
assets/stats-{uz,en,ru}.svg and assets/activity-{uz,en,ru}.svg.

Usage: GH_TOKEN=... python3 scripts/stats.py <username>
"""
import json, os, sys, urllib.request, datetime as dt
from collections import Counter
from html import escape

USER = sys.argv[1] if len(sys.argv) > 1 else "sardorkhonme"
TOKEN = os.environ["GH_TOKEN"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

from kit import DISPLAY, BODY, font_css

FONT = BODY
MONO = BODY
FONTS = "<style>" + font_css("b800", "i400", "i600") + "</style>"
LANG_COLORS = ["#12d593", "#9b87f5", "#ffcf5c", "#ff8a65", "#5fa0ff", "#5ff5c0", "#e88fd0", "#a3aba7"]
THEMES = {
    "light": dict(bg="#f6f4ee", card="#ffffff", ink="#131614", ink2="#3c4340", muted="#6b726e", faint="#a3aba7",
                  line="#131614", lineop=".1", accent="#0b8f62", head="#131614"),
    "dark": dict(bg="#0e100f", card="#171a18", ink="#f1f4f2", ink2="#c3cac6", muted="#8d9692", faint="#5c6360",
                 line="#ffffff", lineop=".09", accent="#21f1a8", head="#f1f4f2"),
}


STR = {
    "uz": dict(nums=["Yillik hissa", "Commitlar", "Repolar", "Pull request", "Tillar", "GitHub'da"], yr="yil",
               stats="GitHub statistikam", langs="Ko'p ishlatadigan tillarim", other="Boshqa", days="Oxirgi 31 kun",
               sum="{total} ta hissa · eng ko'pi {peak}/kun"),
    "en": dict(nums=["Contributions", "Commits", "Repos", "Pull requests", "Languages", "On GitHub"], yr="yr",
               stats="My GitHub stats", langs="Most used languages", other="Other", days="Last 31 days",
               sum="{total} contributions · peak {peak}/day"),
    "ru": dict(nums=["Вклад за год", "Коммиты", "Репозитории", "Pull requests", "Языки", "На GitHub"], yr="г.",
               stats="Моя статистика GitHub", langs="Часто используемые языки", other="Другие", days="За последние 31 день",
               sum="{total} вкладов · максимум {peak}/день"),
}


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


def stats_svg(user, repos, t, S):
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
        top.append((S["other"], rest))

    vals = [cc["contributionCalendar"]["totalContributions"],
            cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
            user["repositories"]["totalCount"], user["pullRequests"]["totalCount"], len(langs),
            f"{dt.date.today().year - int(user['createdAt'][:4]) or 1}+ {S['yr']}"]
    nums = list(zip(S["nums"], vals))

    W, H = 1200, 300
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">',
         FONTS + '<defs><clipPath id="bar"><rect x="640" y="118" width="512" height="14" rx="7"/></clipPath>'
         '<style>.n{opacity:0;animation:in .7s cubic-bezier(.2,.8,.2,1) forwards}'
         '@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}'
         '.grow{transform-origin:640px 0;transform:scaleX(0);animation:grow 1.4s cubic-bezier(.2,.8,.2,1) .3s forwards}'
         '@keyframes grow{to{transform:scaleX(1)}}</style></defs>',
         f'<rect width="{W}" height="{H}" rx="28" fill="{t['bg']}"/>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" stroke="{t['line']}" stroke-opacity="{t['lineop']}"/>',
         f'<circle cx="54" cy="54" r="5" fill="#12d593"/><text x="70" y="62" font-family="{DISPLAY}" font-weight="800" font-size="26" fill="{t['head']}">{S["stats"]}</text>',
         f'<circle cx="646" cy="54" r="5" fill="#12d593"/><text x="662" y="62" font-family="{DISPLAY}" font-weight="800" font-size="26" fill="{t['head']}">{S["langs"]}</text>',
         f'<path d="M600 48V252" stroke="{t['line']}" stroke-opacity="{t['lineop']}"/>']

    for i, (label, val) in enumerate(nums):
        col, row = i % 3, i // 3
        x, y = 48 + col * 180, 100 + row * 92
        o.append(f'<g class="n" style="animation-delay:{.1 + i * .08:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="164" height="78" rx="18" fill="{t['card']}" stroke="{t['line']}" stroke-opacity="{t['lineop']}"/>'
                 f'<text x="{x + 18}" y="{y + 42}" font-family="{DISPLAY}" font-weight="800" font-size="28" fill="{t['ink']}">{escape(str(val))}</text>'
                 f'<text x="{x + 18}" y="{y + 64}" font-family="{MONO}" font-weight="600" font-size="12" fill="{t['accent']}">{escape(label.upper())}</text></g>')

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
                 f'<text x="{lx + 22}" y="{ly}" font-family="{FONT}" font-weight="600" font-size="16" fill="{t['ink2']}">{escape(name)}</text>'
                 f'<text x="{lx + 230}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="14" fill="{t['muted']}">{100 * size / total:.1f}%</text></g>')
    o.append('</svg>')
    return "\n".join(o)


def activity_svg(user, t, S):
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
         FONTS + f'<defs><linearGradient id="a" x1="0" y1="{T}" x2="0" y2="{T + ph}" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#21f1a8" stop-opacity=".4"/>'
         '<stop offset="100%" stop-color="#21f1a8" stop-opacity="0"/></linearGradient>'
         '<style>.draw{stroke-dasharray:3000;stroke-dashoffset:3000;animation:draw 2.2s cubic-bezier(.4,0,.2,1) forwards}'
         '@keyframes draw{to{stroke-dashoffset:0}}.fade{opacity:0;animation:fade 1s ease 1.2s forwards}@keyframes fade{to{opacity:1}}'
         '.p{animation:p 2.4s ease-in-out infinite}@keyframes p{0%,100%{opacity:.4}50%{opacity:1}}</style></defs>',
         f'<rect width="{W}" height="{H}" rx="28" fill="{t['bg']}"/>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" stroke="{t['line']}" stroke-opacity="{t['lineop']}"/>',
         f'<circle cx="54" cy="50" r="5" fill="#12d593"/><text x="70" y="58" font-family="{DISPLAY}" font-weight="800" font-size="26" fill="{t['head']}">{S["days"]}</text>',
         f'<text x="{W - 48}" y="58" text-anchor="end" font-family="{MONO}" font-weight="600" font-size="15" fill="{t['muted']}">{S["sum"].format(total=total, peak=max(vals))}</text>']
    for k in range(5):
        y = T + ph * k / 4
        o.append(f'<path d="M{L} {y:.1f}H{W - R}" stroke="{t['line']}" stroke-opacity="{t['lineop']}"/>'
                 f'<text x="{L - 14}" y="{y + 4:.1f}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t['faint']}">{round(mx * (4 - k) / 4)}</text>')
    for i, d in enumerate(days):
        if i % 5 == 0 or i == len(days) - 1:
            dd = dt.date.fromisoformat(d["date"])
            o.append(f'<text x="{pts[i][0]:.1f}" y="{H - 24}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{t['faint']}">{dd.day:02d}.{dd.month:02d}</text>')
    o.append(f'<path class="fade" d="{area}" fill="url(#a)"/>')
    o.append(f'<path class="draw" d="{line}" stroke="#12d593" stroke-width="3" stroke-linecap="round"/>')
    for (x, y), v in zip(pts, vals):
        if v:
            o.append(f'<circle class="fade" cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{t['bg']}" stroke="#12d593" stroke-width="2"/>')
    x, y = pts[-1]
    o.append(f'<circle class="p" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#21f1a8" fill-opacity=".45"/>')
    o.append('</svg>')
    return "\n".join(o)


if __name__ == "__main__":
    user, repos = fetch()
    os.makedirs(OUT, exist_ok=True)
    t = THEMES["dark"]  # one theme (dark first): GitHub only resolves <picture> variants on page load
    for loc, S in STR.items():
        open(os.path.join(OUT, f"stats-{loc}.svg"), "w").write(stats_svg(user, repos, t, S))
        open(os.path.join(OUT, f"activity-{loc}.svg"), "w").write(activity_svg(user, t, S))
    print("ok")
