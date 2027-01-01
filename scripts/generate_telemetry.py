#!/usr/bin/env python3
"""
Standalone generator for assets/github-telemetry.svg (Cozy Starry-Night Pixel Art).
Uses Python stdlib only so GitHub Actions runs in ~2 seconds with zero dependencies.
Queries the GitHub GraphQL API using GITHUB_TOKEN from the environment.
"""
from __future__ import annotations

import json
import os
import urllib.request
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "UdeepChowdary")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "github-telemetry.svg"

# Palette — Cozy Starry-Night Pixel Art (matched to avatar & night coding GIF)
C_SKY_TOP = "#040914"
C_SKY_MID = "#0c1d3d"
C_SKY_BOT = "#173159"
C_PANEL   = "#071329"
C_BORDER  = "#5a82b0"
C_BORDER_DIM = "#2b4a73"
C_CREAM   = "#e8d9c5"
C_CREAM_HI = "#f7ede0"
C_STAR    = "#b8d4f8"
C_WHITE   = "#f2f7ff"
C_MUTED   = "#8fb2d6"
C_DIM     = "#5e81a6"

# Crisp 5x7 bitmap font (digits + uppercase + minimal punctuation)
FONT_5X7: dict[str, list[str]] = {
    "0": ["01110","10001","10011","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00110","01000","10000","11111"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","11110","00001","00001","10001","01110"],
    "6": ["01110","10000","11110","10001","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00010","01100"],
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01111","10000","10000","10111","10001","10001","01110"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "J": ["00111","00010","00010","00010","10010","10010","01100"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "Q": ["01110","10001","10001","10001","10101","10010","01101"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "X": ["10001","10001","01010","00100","01010","10001","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "Z": ["11111","00001","00010","00100","01000","10000","11111"],
    "d": ["00001","00001","01111","10001","10001","10001","01111"],
    "+": ["00000","00100","00100","11111","00100","00100","00000"],
    "%": ["11001","11010","00010","00100","01000","01011","10011"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    " ": ["000","000","000","000","000","000","000"],
}


def pixel_text(text: str, x: int, y: int, scale: int, fill: str, spacing: int = 1, align: str = "left") -> str:
    cols = []
    for ch in text:
        g = FONT_5X7.get(ch) or FONT_5X7.get(ch.upper(), FONT_5X7[" "])
        cols.append(g)
    total_units = sum(len(g[0]) for g in cols) + spacing * max(0, len(cols) - 1)
    total_w = total_units * scale
    ox = x
    if align == "center":
        ox = x - total_w // 2
    elif align == "right":
        ox = x - total_w
    rects = []
    cx = ox
    for g in cols:
        gw = len(g[0])
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rects.append(f'<rect x="{cx + rx * scale}" y="{y + ry * scale}" width="{scale}" height="{scale}" fill="{fill}"/>')
        cx += (gw + spacing) * scale
    return "".join(rects)


def stepped_box(x: int, y: int, w: int, h: int, fill: str, stroke: str, b: int = 4) -> str:
    """Draw a crisp 16-bit notched/stepped pixel box (pixel corner notch size = b)."""
    # Stepped polygon cutting out the 4 outer corners cleanly
    pts = [
        (x + b, y), (x + w - b, y),
        (x + w - b, y + b), (x + w, y + b),
        (x + w, y + h - b), (x + w - b, y + h - b),
        (x + w - b, y + h), (x + b, y + h),
        (x + b, y + h - b), (x, y + h - b),
        (x, y + b), (x + b, y + b),
    ]
    pstr = " ".join(f"{px},{py}" for px, py in pts)
    return f'<polygon points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="2" shape-rendering="crispEdges"/>'


def fetch_stats() -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
          totalCount
          nodes {
            name
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } }
            }
          }
        }
        pullRequests { totalCount }
        issues { totalCount }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks { contributionDays { contributionCount date } }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "UdeepChowdary-Telemetry",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    if "errors" in raw:
        raise RuntimeError(f"GraphQL errors: {raw['errors']}")
    d = raw["data"]["user"]
    repos = d["repositories"]["nodes"]
    langs: dict[str, int] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs[n] = langs.get(n, 0) + e["size"]
    tot_bytes = sum(langs.values()) or 1
    top5 = sorted(langs.items(), key=lambda x: -x[1])[:5]
    top_pcts = [(n, round(b * 100 / tot_bytes, 1)) for n, b in top5]
    other_pct = round(max(0.0, 100.0 - sum(p for _, p in top_pcts)), 1)
    if other_pct > 0:
        top_pcts.append(("Other", other_pct))

    cc = d["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [day for w in cal["weeks"] for day in w["contributionDays"]]
    longest = cur = 0
    for day in days:
        if day["contributionCount"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    cur_streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        cur_streak += 1
        idx -= 1

    months: OrderedDict[str, int] = OrderedDict()
    for day in days:
        m = day["date"][:7]
        months[m] = months.get(m, 0) + day["contributionCount"]
    month_items = list(months.items())[-12:]
    # Drop trailing partial month if it's day 1-3 and tiny so skyline ends on full energy
    now = datetime.now(timezone.utc)
    if len(month_items) == 12 and month_items[-1][0] == now.strftime("%Y-%m") and now.day <= 5:
        month_items = month_items[:-1]
    else:
        month_items = month_items[-11:]

    return {
        "total_contribs": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "repos": d["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "prs": d["pullRequests"]["totalCount"],
        "issues": d["issues"]["totalCount"],
        "followers": d["followers"]["totalCount"],
        "longest_streak": longest,
        "current_streak": cur_streak,
        "langs": top_pcts,
        "months": month_items,
        "updated": now.strftime("%b %Y").upper(),
    }


def render_pixel_flame(x: int, y: int, s: int = 3) -> str:
    """Tiny cozy pixel flame sprite."""
    grid = [
        "0001000",
        "0011000",
        "0011100",
        "0112110",
        "1123211",
        "1233321",
        "0123210",
        "0011100",
    ]
    colors = {"1": "#c98b5b", "2": "#e8c492", "3": "#fff5df"}
    out = []
    for ry, row in enumerate(grid):
        for rx, ch in enumerate(row):
            if ch in colors:
                out.append(f'<rect x="{x + rx*s}" y="{y + ry*s}" width="{s}" height="{s}" fill="{colors[ch]}"/>')
    return "".join(out)


def render_svg(data: dict) -> str:
    W, H = 1200, 384
    lang_colors = [C_CREAM, C_STAR, "#5a8ec7", "#3b6594", "#c7ab88", "#274368"]
    month_names = {"01":"JAN","02":"FEB","03":"MAR","04":"APR","05":"MAY","06":"JUN",
                   "07":"JUL","08":"AUG","09":"SEP","10":"OCT","11":"NOV","12":"DEC"}

    # Segmented pixel language bar (52 segments × 10px = 520px total)
    segs = 52
    seg_w = 8
    seg_gap = 2
    seg_colors = []
    for i, (_, pct) in enumerate(data["langs"]):
        count = max(1, round(pct / 100 * segs))
        seg_colors.extend([lang_colors[i % len(lang_colors)]] * count)
    seg_colors = (seg_colors + [lang_colors[-1]] * segs)[:segs]
    lang_bar = "".join(
        f'<rect x="{640 + i*(seg_w+seg_gap)}" y="96" width="{seg_w}" height="16" fill="{c}"/>'
        for i, c in enumerate(seg_colors)
    )

    # Language legend (2 rows × 3 cols)
    legend = []
    for i, (name, pct) in enumerate(data["langs"][:6]):
        col = i % 3
        row = i // 3
        lx = 640 + col * 176
        ly = 132 + row * 28
        c = lang_colors[i % len(lang_colors)]
        legend.append(f'<rect x="{lx}" y="{ly}" width="10" height="10" fill="{c}"/>')
        label = name if len(name) <= 10 else name[:9] + "."
        legend.append(
            f'<text x="{lx+18}" y="{ly+10}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="13" fill="{C_WHITE}">'
            f'{label} <tspan fill="{C_MUTED}">{pct:.1f}%</tspan></text>'
        )

    # Pixel bar skyline chart for 2026 momentum
    months = data["months"]
    max_v = max([v for _, v in months] + [1])
    peak_m, peak_v = max(months, key=lambda x: x[1])
    peak_label = f"{month_names.get(peak_m[5:7], peak_m)} {peak_m[:4]}"
    chart_x0 = 60
    chart_w = 1080
    bar_step = chart_w // max(1, len(months))
    bar_w = 48
    base_y = 332
    max_h = 74
    bars = []
    for i, (ym, val) in enumerate(months):
        bx = chart_x0 + i * bar_step + (bar_step - bar_w) // 2
        bh = max(4, round((val / max_v) * max_h)) if val > 0 else 4
        # Chunk into 8px tall pixel blocks with 2px gap
        block_h = 8
        block_gap = 2
        n_blocks = max(1, bh // (block_h + block_gap))
        is_peak = (ym == peak_m and val > 0)
        for b in range(n_blocks):
            by = base_y - (b + 1) * block_h - b * block_gap
            if is_peak:
                col = C_CREAM_HI if b >= n_blocks - 2 else C_CREAM
            elif val == 0:
                col = "#1d3556"
            else:
                col = C_STAR if b == n_blocks - 1 else ("#6c95c4" if b >= n_blocks // 2 else "#3a618f")
            bars.append(f'<rect x="{bx}" y="{by}" width="{bar_w}" height="{block_h}" fill="{col}"/>')
        # Top cap value for peak or top 2 months
        if val > 0 and (is_peak or val >= max_v * 0.78):
            top_y = base_y - n_blocks * block_h - max(0, n_blocks - 1) * block_gap - 8
            tcol = C_CREAM if is_peak else C_STAR
            bars.append(
                f'<text x="{bx + bar_w//2}" y="{top_y}" text-anchor="middle" '
                f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5" font-weight="700" fill="{tcol}">{val}</text>'
            )
        m_lbl = month_names.get(ym[5:7], ym[5:7])
        lbl_col = C_CREAM if is_peak else C_MUTED
        bars.append(
            f'<text x="{bx + bar_w//2}" y="{base_y + 20}" text-anchor="middle" '
            f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" fill="{lbl_col}">{m_lbl}</text>'
        )

    # Pixel KPI blocks
    kpis = [
        (str(data["total_contribs"]), "CONTRIBS 1Y", f'{data["commits"]} commits', C_CREAM),
        (str(data["repos"]),          "ORIG REPOS",  "owner non-fork",            C_WHITE),
        (str(data["prs"]),            "PULL REQS",   f'{data["issues"]} issues',  C_WHITE),
        (str(data["stars"]),          "STARS",       f'{data["followers"]} followers', C_WHITE),
    ]
    kpi_svg = []
    for i, (num, lbl, sub, col) in enumerate(kpis):
        kx = 52 + i * 134
        if i > 0:
            kpi_svg.append(f'<rect x="{kx - 16}" y="78" width="2" height="84" fill="{C_BORDER_DIM}"/>')
        kpi_svg.append(pixel_text(num, kx, 82, scale=4, fill=col, spacing=1))
        kpi_svg.append(
            f'<text x="{kx}" y="128" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" font-weight="700" fill="{C_STAR}" letter-spacing="0.6">{lbl}</text>'
        )
        kpi_svg.append(
            f'<text x="{kx}" y="148" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" fill="{C_DIM}">{sub}</text>'
        )

    # Streak badge right beside panel title inside bottom strip
    cur_s = f'{data["current_streak"]}d'
    lng_s = f'{data["longest_streak"]}d'

    return f'''<svg width="100%" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{C_SKY_TOP}"/>
      <stop offset="55%" stop-color="{C_SKY_MID}"/>
      <stop offset="100%" stop-color="{C_SKY_BOT}"/>
    </linearGradient>
    <style>
      .tw {{ animation: tw 2.8s steps(2, end) infinite; }}
      .tw2 {{ animation: tw 3.6s steps(2, end) infinite 1s; }}
      @keyframes tw {{ 0%, 100% {{ opacity: 0.4; }} 50% {{ opacity: 1; }} }}
    </style>
  </defs>

  <!-- Outer stepped pixel frame -->
  {stepped_box(4, 4, W-8, H-8, "url(#bg)", C_BORDER, b=8)}

  <!-- Subtle corner pixel stars -->
  <rect class="tw" x="1172" y="18" width="4" height="4" fill="{C_CREAM}"/>
  <rect class="tw2" x="22" y="20" width="4" height="4" fill="{C_STAR}"/>

  <!-- TOP LEFT PANEL: GITHUB SNAPSHOT -->
  {stepped_box(28, 28, 566, 162, C_PANEL, C_BORDER_DIM, b=6)}
  <rect x="48" y="46" width="8" height="8" fill="{C_CREAM}" class="tw"/>
  <text x="64" y="55" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5" font-weight="700" fill="{C_CREAM}" letter-spacing="1.2">GITHUB SNAPSHOT</text>
  <text x="572" y="55" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" fill="{C_MUTED}">@{USERNAME} · {data["updated"]}</text>
  {"".join(kpi_svg)}

  <!-- TOP RIGHT PANEL: LANGUAGE SPECTRUM -->
  {stepped_box(614, 28, 558, 162, C_PANEL, C_BORDER_DIM, b=6)}
  <rect x="638" y="46" width="8" height="8" fill="{C_STAR}" class="tw2"/>
  <text x="654" y="55" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5" font-weight="700" fill="{C_STAR}" letter-spacing="1.2">LANGUAGE SPECTRUM</text>
  <text x="1150" y="55" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" fill="{C_MUTED}">NON-FORK BYTES</text>
  {lang_bar}
  {"".join(legend)}

  <!-- BOTTOM PANEL: STREAK + MOMENTUM SKYLINE -->
  {stepped_box(28, 208, 1144, 154, C_PANEL, C_BORDER_DIM, b=6)}
  {render_pixel_flame(48, 220, s=2)}
  <text x="70" y="232" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5" font-weight="700" fill="{C_CREAM}" letter-spacing="1.2">CONTRIBUTION SKYLINE</text>

  <!-- Folded streak chips -->
  <rect x="748" y="218" width="184" height="22" fill="#0d2143" stroke="{C_CREAM}" stroke-width="1"/>
  <text x="840" y="233" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" font-weight="700" fill="{C_CREAM}">STREAK: {cur_s} · BEST: {lng_s}</text>
  <rect x="944" y="218" width="206" height="22" fill="#0d2143" stroke="{C_STAR}" stroke-width="1"/>
  <text x="1047" y="233" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" font-weight="700" fill="{C_STAR}">PEAK: {peak_label} ({peak_v})</text>

  <!-- Pixel horizon baseline -->
  <rect x="52" y="334" width="1096" height="2" fill="{C_BORDER_DIM}"/>
  {"".join(bars)}
</svg>
'''


def main() -> None:
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN or GH_TOKEN is required to query GraphQL.")
    data = fetch_stats()
    svg = render_svg(data)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(svg)} bytes) — {data['total_contribs']} contribs, peak {max(v for _, v in data['months'])}")


if __name__ == "__main__":
    main()
