"""Draws assets/dashboard-{dark,light}.svg from live GitHub data.

Runs in a GitHub Action (see .github/workflows/dashboard.yml).
Needs GITHUB_TOKEN and LOGIN in the environment. Pass --sample to
render with made-up numbers for a local layout check.
"""
import json, os, sys, urllib.request
from datetime import date
from html import escape

LOGIN = os.environ.get("LOGIN", "Ryzzz44")
QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        body = json.load(r)
    if "errors" in body:
        sys.exit(f"GraphQL error: {body['errors']}")
    u = body["data"]["user"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        if repo["name"].lower() == LOGIN.lower():
            continue  # skip this profile repo's own script
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    return {
        "contributions": cal["totalContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "followers": u["followers"]["totalCount"],
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]],
        "first_day": cal["weeks"][0]["contributionDays"][0]["date"],
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }


def sample():
    import random
    random.seed(3)
    weeks = [[random.choice([0, 0, 0, 1, 2, 4, 7]) for _ in range(7)] for _ in range(53)]
    return {"contributions": 294, "repos": 7, "stars": 1, "followers": 2, "weeks": weeks,
            "first_day": "2025-12-07",
            "langs": [("HTML", 90000), ("JavaScript", 40000), ("Java", 30000), ("CSS", 20000)]}


THEMES = {
    "dark": dict(bg="#13293D", panel="#16324A", line="#21445F", ink="#F7F9FB", sub="#9FB3C4",
                 heat=["#1C3A52", "#1F5577", "#2873A0", "#2E86AB", "#7CC4E4"], accent="#F2B33D",
                 bars=["#2E86AB", "#F2B33D", "#7CC4E4", "#5B8DB8", "#9FB3C4"]),
    "light": dict(bg="#EEF3F7", panel="#EEF3F7", line="#D3DEE7", ink="#13293D", sub="#5B6B7A",
                  heat=["#DAE4EC", "#B5D6E7", "#7FB8D6", "#2E86AB", "#1D5E7E"], accent="#E0A12A",
                  bars=["#2E86AB", "#E0A12A", "#7FB8D6", "#1D5E7E", "#9FB3C4"]),
}
FONT = "Segoe UI, Helvetica Neue, Helvetica, Arial, sans-serif"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def text(x, y, s, size, fill, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def render(d, t):
    W, out = 1200, []
    # Stat strip: one panel, four columns split by dividers
    out.append(f'<rect x="0" y="0" width="{W}" height="120" rx="14" fill="{t["panel"]}"/>')
    stats = [("Contributions, past year", d["contributions"]), ("Public repositories", d["repos"]),
             ("Stars earned", d["stars"]), ("Followers", d["followers"])]
    col = W / 4
    for i, (label, val) in enumerate(stats):
        x = i * col + 32
        if i:
            out.append(f'<rect x="{i*col}" y="28" width="1" height="64" fill="{t["line"]}"/>')
        out.append(text(x, 70, f"{val:,}", 40, t["ink"], 700, extra='letter-spacing="-1"'))
        out.append(text(x, 96, label, 15, t["sub"]))

    # Heatmap panel
    y0 = 144
    out.append(f'<rect x="0" y="{y0}" width="{W}" height="220" rx="14" fill="{t["panel"]}"/>')
    out.append(text(32, y0 + 40, "Contribution activity", 18, t["ink"], 600))
    out.append(text(W - 32, y0 + 40, f'{d["contributions"]:,} in the last year', 15, t["sub"], anchor="end"))
    weeks = d["weeks"]
    peak = max([c for w in weeks for c in w] + [1])
    s, g = 15, 4
    gx = (W - len(weeks) * (s + g) + g) / 2
    gy = y0 + 76
    start = date.fromisoformat(d["first_day"])
    last_month = None
    for wi, w in enumerate(weeks):
        m = date.fromordinal(start.toordinal() + wi * 7).month
        if m != last_month and wi < len(weeks) - 2:
            out.append(text(gx + wi * (s + g), gy - 10, MONTHS[m - 1], 12, t["sub"]))
            last_month = m
        for di, c in enumerate(w):
            lvl = 0 if c == 0 else min(4, 1 + int(3 * (c / peak) ** 0.5))
            out.append(f'<rect x="{gx+wi*(s+g):.1f}" y="{gy+di*(s+g)}" width="{s}" height="{s}" rx="3" fill="{t["heat"][lvl]}"/>')

    # Languages panel: one stacked bar plus legend
    y1 = y0 + 244
    out.append(f'<rect x="0" y="{y1}" width="{W}" height="128" rx="14" fill="{t["panel"]}"/>')
    out.append(text(32, y1 + 40, "Languages across my repositories", 18, t["ink"], 600))
    langs = d["langs"][:5]
    total = sum(v for _, v in langs) or 1
    bx, bw = 32, W - 64
    out.append(f'<clipPath id="bar"><rect x="{bx}" y="{y1+58}" width="{bw}" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">')
    x = bx
    for i, (name, v) in enumerate(langs):
        w = bw * v / total
        out.append(f'<rect x="{x:.1f}" y="{y1+58}" width="{w+1:.1f}" height="12" fill="{t["bars"][i]}"/>')
        x += w
    out.append("</g>")
    lx = bx
    for i, (name, v) in enumerate(langs):
        label = f"{name} {100*v/total:.0f}%"
        out.append(f'<circle cx="{lx+6}" cy="{y1+98}" r="6" fill="{t["bars"][i]}"/>')
        out.append(text(lx + 20, y1 + 103, label, 15, t["sub"]))
        lx += 44 + 8.6 * len(label)
    if not langs:
        out.append(text(bx, y1 + 103, "No language data yet", 15, t["sub"]))

    H = y1 + 128
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + "".join(out) + "</svg>\n")


if __name__ == "__main__":
    data = sample() if "--sample" in sys.argv else fetch()
    outdir = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "assets"
    os.makedirs(outdir, exist_ok=True)
    for name, theme in THEMES.items():
        with open(os.path.join(outdir, f"dashboard-{name}.svg"), "w") as f:
            f.write(render(data, theme))
    print("wrote dashboard SVGs", {k: data[k] for k in ("contributions", "repos", "stars", "followers")})
