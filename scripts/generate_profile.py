#!/usr/bin/env python3
"""
Zero-dependency SVG & README generator for Chakrika6/Chakrika6.
Generates:
  - assets/neofetch_dark.svg  & assets/neofetch_light.svg  (Andrew6rant-style ASCII portrait + live neofetch stats)
  - assets/cli_dark.svg       & assets/cli_light.svg       (Interactive Project CLI live terminal output)
  - README.md                                              (Hybrid Neofetch + Interactive Project CLI README)
"""

import datetime
import html
import json
import os
import textwrap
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
        "public_repos": 12,
        "contributed_repos": 18,
        "stars": 8,
        "followers": 14,
        "commits": 145,
        "prs": 16,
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

        # Search total commits & PRs authored by user across public repos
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


def render_portrait_svg_lines(portrait, theme="dark", x0=24, y0=46, char_w=6.35, line_h=11.6):
    shades = portrait["shadesDark"] if theme == "dark" else portrait["shadesLight"]
    svg_lines = []
    for r, row in enumerate(portrait["grid"]):
        y = y0 + r * line_h
        # Group consecutive cells with identical shade to minimize SVG DOM nodes
        runs = []
        c = 0
        n = len(row)
        while c < n:
            if row[c]["s"] < 0:
                c += 1
                continue
            s_idx = row[c]["s"]
            start_c = c
            chars = []
            while c < n and row[c]["s"] == s_idx:
                chars.append(row[c]["ch"])
                c += 1
            runs.append((start_c, shades[s_idx], "".join(chars)))
        if not runs:
            continue
        tspans = []
        for start_c, color, text in runs:
            x = round(x0 + start_c * char_w, 2)
            tspans.append(f'<tspan x="{x}" fill="{color}">{esc(text)}</tspan>')
        svg_lines.append(f'<text y="{y:.1f}" xml:space="preserve">{"".join(tspans)}</text>')
    return "\n    ".join(svg_lines)


def dot_row(y, key, val, palette, total_cols=54, char_w=7.35, x0=452):
    """Renders an Andrew6rant-style `Key:........... Value` terminal row."""
    key_str = f"{key}:"
    dots_count = max(2, total_cols - len(key_str) - len(val))
    dots = "." * dots_count
    x_dots = round(x0 + len(key_str) * char_w + 3, 1)
    x_val = round(x0 + (len(key_str) + dots_count) * char_w + 6, 1)
    return (
        f'<text y="{y}">'
        f'<tspan x="{x0}" fill="{palette["key"]}" font-weight="600">{esc(key_str)}</tspan>'
        f'<tspan x="{x_dots}" fill="{palette["dots"]}">{dots}</tspan>'
        f'<tspan x="{x_val}" fill="{palette["val"]}">{esc(val)}</tspan>'
        f"</text>"
    )


def build_neofetch_svg(portrait, stats, theme="dark"):
    if theme == "dark":
        pal = {
            "bg": "#0d1117",
            "border": "#30363d",
            "title_bg": "#161b22",
            "header": "#c9d1d9",
            "accent": "#58a6ff",
            "key": "#ffa657",
            "dots": "#30363d",
            "val": "#c9d1d9",
            "sec": "#79c0ff",
            "green": "#3fb950",
            "red": "#f85149",
            "muted": "#8b949e",
        }
    else:
        pal = {
            "bg": "#ffffff",
            "border": "#d0d7de",
            "title_bg": "#f6f8fa",
            "header": "#24292f",
            "accent": "#0969da",
            "key": "#bc4c00",
            "dots": "#d0d7de",
            "val": "#24292f",
            "sec": "#0550ae",
            "green": "#1a7f37",
            "red": "#cf222e",
            "muted": "#57606a",
        }

    portrait_markup = render_portrait_svg_lines(portrait, theme=theme, x0=22, y0=54, char_w=6.2, line_h=11.5)

    x0 = 448
    cw = 7.25
    cols = 69
    rows = []

    # Header: chakrika@github
    rows.append(
        f'<text x="{x0}" y="56" font-size="14" font-weight="700">'
        f'<tspan fill="{pal["green"]}">chakrika</tspan>'
        f'<tspan fill="{pal["muted"]}">@</tspan>'
        f'<tspan fill="{pal["accent"]}">github</tspan>'
        f'<tspan fill="{pal["muted"]}" font-weight="400">  —  T. Chakrika</tspan>'
        f"</text>"
    )
    rows.append(f'<text x="{x0}" y="72" fill="{pal["muted"]}">{"—" * 62}</text>')

    spec_items = [
        ("OS", "Windows 11, Linux (WSL2), Chrome MV3"),
        ("Host", "M.S. Ramaiah Institute of Technology (MSRIT)"),
        ("Kernel", "B.E. Computer Science & Engg (CGPA: 9.43)"),
        ("Focus", "Agentic AI, Multi-Agent Systems & Full-Stack"),
        ("IDE", "VS Code, Antigravity, Docker, Git"),
        (None, None),
        ("Languages.Code", "Python, JavaScript, TypeScript, Java, C, SQL"),
        ("Stack.Backend", "Node.js, Express, FastAPI, Next.js, WebSockets"),
        ("Stack.AI_Data", "Google ADK, Gemini API, Postgres, Mongo, Supabase"),
        ("Recognition", "Fidelity Finalist • Samsung PRISM • IEEE WIE/CS"),
    ]

    y = 92
    for k, v in spec_items:
        if k is None:
            y += 10
            continue
        rows.append(dot_row(y, k, v, pal, total_cols=cols, char_w=cw, x0=x0))
        y += 20

    # Contact section
    y += 8
    rows.append(
        f'<text x="{x0}" y="{y}" fill="{pal["sec"]}" font-weight="600">'
        f'— Contact {"—" * 52}</text>'
    )
    y += 20
    for k, v in [
        ("Email.Personal", "tayichakrika2006@gmail.com"),
        ("LinkedIn", "in/tayi-chakrika-422259328"),
        ("GitHub", "github.com/Chakrika6"),
        ("Location", "Bengaluru / Hyderabad, India"),
    ]:
        rows.append(dot_row(y, k, v, pal, total_cols=cols, char_w=cw, x0=x0))
        y += 20

    # GitHub Stats section
    y += 8
    rows.append(
        f'<text x="{x0}" y="{y}" fill="{pal["sec"]}" font-weight="600">'
        f'— GitHub Stats {"—" * 47}</text>'
    )
    y += 20
    repos_val = f'{stats["public_repos"]} public  |  Stars: {stats["stars"]}'
    commits_val = f'{stats["commits"]}+ total |  PRs: {stats["prs"]}  |  Followers: {stats["followers"]}'
    rows.append(dot_row(y, "Repositories", repos_val, pal, total_cols=cols, char_w=cw, x0=x0))
    y += 20
    rows.append(dot_row(y, "Activity", commits_val, pal, total_cols=cols, char_w=cw, x0=x0))
    y += 26

    # Classic Neofetch ANSI color blocks
    ansi_colors = ["#484f58", "#f85149", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", "#c9d1d9"]
    swatches = []
    for i, col in enumerate(ansi_colors):
        rx = x0 + i * 24
        swatches.append(f'<rect x="{rx}" y="{y - 10}" width="18" height="10" rx="2" fill="{col}" />')
    rows.append("".join(swatches))

    right_markup = "\n    ".join(rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="980" height="512" viewBox="0 0 980 512" role="img" aria-label="T. Chakrika Neofetch Terminal Profile">
  <style>
    .mono {{
      font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'Courier New', monospace;
      font-size: 12.2px;
    }}
    .ascii {{
      font-family: Consolas, 'Cascadia Mono', 'JetBrains Mono', 'Courier New', monospace;
      font-size: 11px;
    }}
  </style>
  <rect x="1" y="1" width="978" height="510" rx="10" fill="{pal["bg"]}" stroke="{pal["border"]}" stroke-width="1.5"/>
  <path d="M 1 11 A 10 10 0 0 1 11 1 L 969 1 A 10 10 0 0 1 979 11 L 979 32 L 1 32 Z" fill="{pal["title_bg"]}"/>
  <line x1="1" y1="32" x2="979" y2="32" stroke="{pal["border"]}" stroke-width="1"/>
  <circle cx="18" cy="16.5" r="5" fill="#f85149"/>
  <circle cx="34" cy="16.5" r="5" fill="#d29922"/>
  <circle cx="50" cy="16.5" r="5" fill="#3fb950"/>
  <text x="490" y="21" text-anchor="middle" class="mono" font-size="11.5" fill="{pal["muted"]}">chakrika@msrit: ~ (neofetch)</text>

  <g class="ascii">
    {portrait_markup}
  </g>

  <g class="mono">
    {right_markup}
  </g>
</svg>
"""


def build_cli_svg(projects_state, theme="dark"):
    if theme == "dark":
        pal = {
            "bg": "#0d1117",
            "border": "#30363d",
            "title_bg": "#161b22",
            "card_bg": "#161b22",
            "text": "#c9d1d9",
            "muted": "#8b949e",
            "green": "#3fb950",
            "cyan": "#58a6ff",
            "orange": "#ffa657",
            "purple": "#d2a8ff",
        }
    else:
        pal = {
            "bg": "#ffffff",
            "border": "#d0d7de",
            "title_bg": "#f6f8fa",
            "card_bg": "#f6f8fa",
            "text": "#24292f",
            "muted": "#57606a",
            "green": "#1a7f37",
            "cyan": "#0969da",
            "orange": "#bc4c00",
            "purple": "#8250df",
        }

    active_id = projects_state.get("activeProject", "mirror-canvas")
    proj = projects_state["projects"].get(active_id) or list(projects_state["projects"].values())[0]
    actor = projects_state.get("lastTriggeredBy", "Chakrika6")
    runs = int(projects_state.get("totalCommandsRun", 1))
    now_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines_svg = []
    # Prompt line
    lines_svg.append(
        f'<text x="24" y="58">'
        f'<tspan fill="{pal["green"]}" font-weight="700">visitor@chakrika</tspan>'
        f'<tspan fill="{pal["muted"]}">:</tspan>'
        f'<tspan fill="{pal["cyan"]}" font-weight="700">~/projects</tspan>'
        f'<tspan fill="{pal["muted"]}">$ </tspan>'
        f'<tspan fill="{pal["text"]}" font-weight="600">{esc(proj["cmd"])}</tspan>'
        f"</text>"
    )

    # Project Title + Tag
    lines_svg.append(
        f'<rect x="22" y="72" width="936" height="196" rx="8" fill="{pal["card_bg"]}" stroke="{pal["border"]}" stroke-width="1"/>'
    )
    lines_svg.append(
        f'<text x="38" y="98" font-size="14" font-weight="700" fill="{pal["orange"]}">&gt;&gt; {esc(proj["name"])}</text>'
    )
    lines_svg.append(
        f'<text x="942" y="98" text-anchor="end" font-size="11.5" fill="{pal["purple"]}">[{esc(proj["tag"])}]</text>'
    )
    lines_svg.append(
        f'<text x="38" y="120" fill="{pal["cyan"]}">stack  :: {esc("  •  ".join(proj["stack"]))}</text>'
    )
    lines_svg.append(
        f'<text x="38" y="140" fill="{pal["muted"]}">source :: {esc(proj["repo"])}</text>'
    )

    y = 166
    for bullet in proj["highlights"][:3]:
        wrapped = textwrap.wrap(bullet, width=112)
        for idx, wline in enumerate(wrapped[:2]):
            prefix = "  * " if idx == 0 else "    "
            lines_svg.append(f'<text x="38" y="{y}" fill="{pal["text"]}">{esc(prefix + wline)}</text>')
            y += 18

    # Status footer bar
    lines_svg.append(
        f'<text x="24" y="290" font-size="11.5" fill="{pal["muted"]}">'
        f'[LIVE] Interactive README  •  Last command triggered by @{esc(actor)}  •  Session #{runs}  •  Updated {now_str}'
        f"</text>"
    )

    body = "\n  ".join(lines_svg)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="980" height="308" viewBox="0 0 980 308" role="img" aria-label="Interactive Project CLI Terminal">
  <style>
    text {{
      font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'Courier New', monospace;
      font-size: 12.2px;
    }}
  </style>
  <rect x="1" y="1" width="978" height="306" rx="10" fill="{pal["bg"]}" stroke="{pal["border"]}" stroke-width="1.5"/>
  <path d="M 1 11 A 10 10 0 0 1 11 1 L 969 1 A 10 10 0 0 1 979 11 L 979 32 L 1 32 Z" fill="{pal["title_bg"]}"/>
  <line x1="1" y1="32" x2="979" y2="32" stroke="{pal["border"]}" stroke-width="1"/>
  <circle cx="18" cy="16.5" r="5" fill="#f85149"/>
  <circle cx="34" cy="16.5" r="5" fill="#d29922"/>
  <circle cx="50" cy="16.5" r="5" fill="#3fb950"/>
  <text x="490" y="21" text-anchor="middle" font-size="11.5" fill="{pal["muted"]}">interactive-cli — zsh — click any command button below to execute live</text>
  {body}
</svg>
"""


def build_readme(projects_state):
    active_id = projects_state.get("activeProject", "mirror-canvas")
    projs = projects_state["projects"]

    cmd_links = []
    order = ["mirror-canvas", "synaptic", "radar", "ajay-vani", "kabadiwala", "kisaan-mitra"]
    for idx, pid in enumerate(order, 1):
        p = projs[pid]
        short_label = pid
        marker = "🟢" if pid == active_id else "⚪"
        issue_url = (
            f"https://github.com/{GITHUB_USER}/{GITHUB_USER}/issues/new"
            f"?title=cli%3Ainspect%3A{pid}"
            f"&body=Hit+%22Submit+new+issue%22+to+execute+%60%24+inspect+--project+{pid}%60+on+the+live+README+terminal%21+(Auto-closes+in+~8s)"
        )
        cmd_links.append(f"[`{marker} {idx}. $ inspect {short_label}`]({issue_url})")

    row1 = " &nbsp; ".join(cmd_links[:3])
    row2 = " &nbsp; ".join(cmd_links[3:])

    quick_cards = []
    for pid in order:
        p = projs[pid]
        bullets = "\n".join(f"- {b}" for b in p["highlights"])
        quick_cards.append(
            f"### [{p['name']}]({p['repo']}) — `{p['year']}`\n"
            f"**{p['tag']}** · `{ ' · '.join(p['stack']) }`\n"
            f"{bullets}\n"
        )
    quick_browse_md = "\n".join(quick_cards)

    return f"""<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/neofetch_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/neofetch_light.svg">
  <img alt="T. Chakrika Neofetch Profile" src="assets/neofetch_dark.svg" width="100%">
</picture>

<br/>

### `>_` Interactive Terminal — Choose a Project to Inspect Live

*Click any command below (and hit **Submit new issue**) to trigger a GitHub Action that dynamically updates the terminal screen below for all visitors!*

{row1}

{row2}

<br/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cli_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/cli_light.svg">
  <img alt="Interactive Project CLI Terminal" src="assets/cli_dark.svg" width="100%">
</picture>

</div>

<details>
<summary><b>⚡ Instant Recruiter View — Browse All 6 Featured Projects (Zero Wait)</b></summary>
<br/>

{quick_browse_md}
</details>
"""


def main():
    with open(os.path.join(DATA_DIR, "portrait_grid.json"), "r", encoding="utf-8") as f:
        portrait = json.load(f)
    with open(os.path.join(DATA_DIR, "projects.json"), "r", encoding="utf-8") as f:
        projects_state = json.load(f)

    stats = fetch_github_stats()

    for theme in ("dark", "light"):
        nf_svg = build_neofetch_svg(portrait, stats, theme=theme)
        with open(os.path.join(ASSETS_DIR, f"neofetch_{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(nf_svg)

        cli_svg = build_cli_svg(projects_state, theme=theme)
        with open(os.path.join(ASSETS_DIR, f"cli_{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(cli_svg)

    readme = build_readme(projects_state)
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    print("Generated neofetch_dark/light.svg, cli_dark/light.svg, and README.md successfully!")


if __name__ == "__main__":
    main()
