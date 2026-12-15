#!/usr/bin/env python3
"""
Zero-dependency theme-adaptive Neofetch SVG & README generator for Chakrika6/Chakrika6.
Works natively across ALL GitHub themes (Light, Light High-Contrast, Dark, Dark Dimmed, Dark High-Contrast)
using transparent-canvas SVGs paired with <picture> prefers-color-scheme switching.
"""

import html
import json
import os
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT, "data")
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

GITHUB_USER = os.environ.get("GH_USERNAME", "Chakrika6")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()


def gh_get(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Chakrika6-Profile-Generator",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_stats():
    stats_file = os.path.join(DATA_DIR, "stats_cache.json")
    cached = {
        "public_repos": 10,
        "contributed_repos": 18,
        "stars": 8,
        "followers": 3,
        "commits": 103,
        "prs": 82,
    }
    if os.path.exists(stats_file):
        try:
            with open(stats_file, "r", encoding="utf-8") as f:
                cached.update(json.load(f))
        except Exception:
            pass

    if os.environ.get("OFFLINE_BUILD") == "1":
        return cached

    try:
        user = gh_get(f"https://api.github.com/users/{GITHUB_USER}")
        repos = gh_get(f"https://api.github.com/users/{GITHUB_USER}/repos?per_page=100&type=all")
        stars = sum(int(r.get("stargazers_count", 0)) for r in repos if isinstance(r, dict))
        cached["public_repos"] = int(user.get("public_repos", cached["public_repos"]))
        cached["followers"] = int(user.get("followers", cached["followers"]))
        cached["stars"] = max(stars, cached.get("stars", 0))

        try:
            req_headers = {
                "Accept": "application/vnd.github.cloak-preview+json",
                "User-Agent": "Chakrika6-Profile-Generator",
            }
            if GITHUB_TOKEN:
                req_headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
            c_req = urllib.request.Request(
                f"https://api.github.com/search/commits?q=author:{GITHUB_USER}",
                headers=req_headers,
            )
            with urllib.request.urlopen(c_req, timeout=10) as r:
                c_data = json.loads(r.read().decode("utf-8"))
                if "total_count" in c_data:
                    cached["commits"] = max(int(c_data["total_count"]), 65)
        except Exception:
            pass

        try:
            pr_data = gh_get(f"https://api.github.com/search/issues?q=author:{GITHUB_USER}+type:pr")
            if "total_count" in pr_data:
                cached["prs"] = int(pr_data["total_count"])
        except Exception:
            pass

        with open(stats_file, "w", encoding="utf-8") as f:
            json.dump(cached, f, indent=2)
    except Exception as exc:
        print(f"[warn] Using cached GitHub stats ({exc})")

    return cached


def esc(s):
    return html.escape(str(s), quote=True)


def render_portrait_svg_paths(theme_dots, x0=22, y0=46, pitch=3):
    """Renders 132x144 integer-pitched stipple portrait as 8 crisp vector <path> layers (zero Moire, zero font mismatch)."""
    shades = theme_dots["shades"]
    buckets = theme_dots["buckets"]
    paths = []
    for s_idx_str, pts in buckets.items():
        if not pts:
            continue
        color = shades[int(s_idx_str)]
        segs = [f"M{x0 + px * pitch} {y0 + py * pitch}h0.01" for px, py in pts]
        paths.append(
            f'<path d="{"".join(segs)}" stroke="{color}" stroke-width="2.1" stroke-linecap="round" fill="none"/>'
        )
    return "\n    ".join(paths)


def dot_row(y, key, val, pal, x_left=440, x_right=954, est_cw=7.3):
    key_str = f"{key}:"
    line_x1 = round(x_left + len(key_str) * est_cw + 8, 1)
    line_x2 = round(x_right - len(val) * est_cw - 8, 1)
    leader = ""
    if line_x2 > line_x1 + 8:
        leader = (
            f'<line x1="{line_x1}" y1="{y - 3}" x2="{line_x2}" y2="{y - 3}" '
            f'stroke="{pal["dots"]}" stroke-opacity="{pal["dots_op"]}" stroke-width="1.3" '
            f'stroke-dasharray="1.5,4.5" stroke-linecap="round"/>'
        )
    return (
        f"{leader}"
        f'<text x="{x_left}" y="{y}" fill="{pal["key"]}" font-weight="600">{esc(key_str)}</text>'
        f'<text x="{x_right}" y="{y}" text-anchor="end" fill="{pal["val"]}">{esc(val)}</text>'
    )


def build_neofetch_svg(all_dots, stats, theme="dark"):
    if theme == "dark":
        # Transparent canvas blends seamlessly into GitHub Dark (#0d1117), Dark Dimmed (#22272e), and Dark High Contrast (#010409)
        pal = {
            "border": "#8b949e",
            "border_op": "0.28",
            "bar_bg": "#8b949e",
            "bar_op": "0.10",
            "accent": "#58a6ff",
            "key": "#ffa657",
            "dots": "#8b949e",
            "dots_op": "0.32",
            "val": "#e6edf3",
            "sec": "#79c0ff",
            "green": "#3fb950",
            "muted": "#8b949e",
            "swatches": ["#484f58", "#f85149", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", "#e6edf3"],
        }
        theme_dots = all_dots["dark"]
    else:
        # Transparent canvas blends seamlessly into GitHub Light (#ffffff), Light High Contrast, and Light Colorblind
        pal = {
            "border": "#57606a",
            "border_op": "0.28",
            "bar_bg": "#57606a",
            "bar_op": "0.08",
            "accent": "#0969da",
            "key": "#bc4c00",
            "dots": "#57606a",
            "dots_op": "0.30",
            "val": "#1f2328",
            "sec": "#0550ae",
            "green": "#1a7f37",
            "muted": "#57606a",
            "swatches": ["#24292f", "#cf222e", "#1a7f37", "#9a6700", "#0969da", "#8250df", "#1b7c83", "#6e7781"],
        }
        theme_dots = all_dots["light"]

    portrait_markup = render_portrait_svg_paths(theme_dots, x0=22, y0=46, pitch=3)

    x0 = 440
    xr = 954
    rows = []

    rows.append(
        f'<text x="{x0}" y="58" font-size="13.5" font-weight="700">'
        f'<tspan fill="{pal["green"]}">chakrika</tspan>'
        f'<tspan fill="{pal["muted"]}">@</tspan>'
        f'<tspan fill="{pal["accent"]}">github</tspan>'
        f'<tspan fill="{pal["muted"]}" font-weight="400">  —  T. Chakrika</tspan>'
        f"</text>"
    )
    rows.append(
        f'<line x1="{x0}" y1="69" x2="{xr}" y2="69" stroke="{pal["border"]}" stroke-opacity="{pal["border_op"]}" stroke-width="1.2"/>'
    )

    spec_items = [
        ("OS", "Windows 11, Linux (WSL2), Chrome MV3"),
        ("Host", "M.S. Ramaiah Institute of Technology"),
        ("Kernel", "B.E. Computer Science & Engg (9.43 CGPA)"),
        ("Focus", "Agentic AI, Multi-Agent & Full-Stack"),
        ("IDE", "VS Code, Antigravity, Docker, Git"),
        (None, None),
        ("Languages", "Python, JavaScript, TypeScript, Java, C, SQL"),
        ("Backend", "Node.js, Express, FastAPI, Next.js, WS"),
        ("AI & Data", "Google ADK, Gemini, Postgres, Mongo, Supabase"),
        ("Awards", "Fidelity Finalist • Samsung PRISM • IEEE"),
    ]

    y = 92
    for k, v in spec_items:
        if k is None:
            y += 10
            continue
        rows.append(dot_row(y, k, v, pal, x_left=x0, x_right=xr))
        y += 20

    y += 10
    rows.append(
        f'<text x="{x0}" y="{y}" fill="{pal["sec"]}" font-weight="600">— Contact</text>'
        f'<line x1="{x0 + 76}" y1="{y - 4}" x2="{xr}" y2="{y - 4}" stroke="{pal["border"]}" stroke-opacity="{pal["border_op"]}" stroke-width="1.2"/>'
    )
    y += 21
    for k, v in [
        ("Email", "tayichakrika2006@gmail.com"),
        ("LinkedIn", "linkedin.com/in/tayi-chakrika-422259328"),
        ("GitHub", "github.com/Chakrika6"),
        ("Location", "Bengaluru / Hyderabad, India"),
    ]:
        rows.append(dot_row(y, k, v, pal, x_left=x0, x_right=xr))
        y += 20

    y += 10
    rows.append(
        f'<text x="{x0}" y="{y}" fill="{pal["sec"]}" font-weight="600">— GitHub Stats</text>'
        f'<line x1="{x0 + 114}" y1="{y - 4}" x2="{xr}" y2="{y - 4}" stroke="{pal["border"]}" stroke-opacity="{pal["border_op"]}" stroke-width="1.2"/>'
    )
    y += 21
    repos_val = f'{stats["public_repos"]} public  |  Stars: {stats["stars"]}'
    commits_val = f'{stats["commits"]}+ commits  |  PRs: {stats["prs"]}  |  Followers: {stats["followers"]}'
    rows.append(dot_row(y, "Repos", repos_val, pal, x_left=x0, x_right=xr))
    y += 20
    rows.append(dot_row(y, "Activity", commits_val, pal, x_left=x0, x_right=xr))
    y += 26

    swatches = []
    for i, col in enumerate(pal["swatches"]):
        rx = x0 + i * 24
        swatches.append(f'<rect x="{rx}" y="{y - 10}" width="18" height="10" rx="2" fill="{col}" />')
    rows.append("".join(swatches))

    right_markup = "\n    ".join(rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="980" height="494" viewBox="0 0 980 494" role="img" aria-label="T. Chakrika Neofetch Profile">
  <style>
    .mono {{
      font-family: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace;
      font-size: 12px;
    }}
  </style>
  <rect x="1" y="1" width="978" height="492" rx="10" fill="none" stroke="{pal["border"]}" stroke-opacity="{pal["border_op"]}" stroke-width="1.5"/>
  <path d="M 1 11 A 10 10 0 0 1 11 1 L 969 1 A 10 10 0 0 1 979 11 L 979 32 L 1 32 Z" fill="{pal["bar_bg"]}" fill-opacity="{pal["bar_op"]}"/>
  <line x1="1" y1="32" x2="979" y2="32" stroke="{pal["border"]}" stroke-opacity="{pal["border_op"]}" stroke-width="1"/>
  <circle cx="18" cy="16.5" r="5" fill="#f85149"/>
  <circle cx="34" cy="16.5" r="5" fill="#d29922"/>
  <circle cx="50" cy="16.5" r="5" fill="#3fb950"/>
  <text x="490" y="21" text-anchor="middle" class="mono" font-size="11.5" fill="{pal["muted"]}">chakrika@msrit: ~ (neofetch)</text>

  <g>
    {portrait_markup}
  </g>

  <g class="mono">
    {right_markup}
  </g>
</svg>
"""


def build_readme():
    return """<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/neofetch_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/neofetch_light.svg">
  <img alt="T. Chakrika Neofetch Profile" src="assets/neofetch_dark.svg" width="100%">
</picture>

</div>
"""


def main():
    with open(os.path.join(DATA_DIR, "portrait_dots.json"), "r", encoding="utf-8") as f:
        all_dots = json.load(f)

    stats = fetch_github_stats()

    for theme in ("dark", "light"):
        nf_svg = build_neofetch_svg(all_dots, stats, theme=theme)
        with open(os.path.join(ASSETS_DIR, f"neofetch_{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(nf_svg)

    readme = build_readme()
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    print("Generated all-theme transparent neofetch SVGs and clean minimal README.md!")


if __name__ == "__main__":
    main()
