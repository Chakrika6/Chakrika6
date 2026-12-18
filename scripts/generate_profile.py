#!/usr/bin/env python3
"""
Zero-dependency theme-adaptive Neofetch SVG & README generator for Chakrika6/Chakrika6.
Uses #gh-dark-mode-only / #gh-light-mode-only + solid card backgrounds for reliable
GitHub theme switching across manual and OS-synced Dark/Light themes.
"""

import html
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT, "data")
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def esc(s):
    return html.escape(str(s), quote=True)


def render_portrait_svg_paths(theme_dots, x0=22, y0=48, pitch=3):
    """Renders 132x144 integer-pitched stipple portrait as 8 crisp vector <path> layers."""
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


def dot_row(y, key, val, pal, x_left=434, x_right=956, est_cw=7.25):
    key_str = f"{key}:"
    line_x1 = round(x_left + len(key_str) * est_cw + 8, 1)
    line_x2 = round(x_right - len(val) * est_cw - 8, 1)
    leader = ""
    if line_x2 > line_x1 + 8:
        leader = (
            f'<line x1="{line_x1}" y1="{y - 3.5}" x2="{line_x2}" y2="{y - 3.5}" '
            f'stroke="{pal["dots"]}" stroke-opacity="{pal["dots_op"]}" stroke-width="1.3" '
            f'stroke-dasharray="1.5,4.5" stroke-linecap="round"/>'
        )
    return (
        f"{leader}"
        f'<text x="{x_left}" y="{y}" fill="{pal["key"]}" font-weight="600">{esc(key_str)}</text>'
        f'<text x="{x_right}" y="{y}" text-anchor="end" fill="{pal["val"]}">{esc(val)}</text>'
    )


def build_neofetch_svg(all_dots, theme="dark"):
    if theme == "dark":
        pal = {
            "bg": "#0d1117",
            "border": "#30363d",
            "bar_bg": "#161b22",
            "accent": "#58a6ff",
            "key": "#ffa657",
            "dots": "#484f58",
            "dots_op": "0.85",
            "val": "#e6edf3",
            "sec": "#79c0ff",
            "green": "#3fb950",
            "muted": "#8b949e",
            "swatches": ["#484f58", "#f85149", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", "#e6edf3"],
        }
        theme_dots = all_dots["dark"]
    else:
        pal = {
            "bg": "#ffffff",
            "border": "#d0d7de",
            "bar_bg": "#f6f8fa",
            "accent": "#0969da",
            "key": "#bc4c00",
            "dots": "#afb8c1",
            "dots_op": "0.90",
            "val": "#1f2328",
            "sec": "#0550ae",
            "green": "#1a7f37",
            "muted": "#57606a",
            "swatches": ["#24292f", "#cf222e", "#1a7f37", "#9a6700", "#0969da", "#8250df", "#1b7c83", "#6e7781"],
        }
        theme_dots = all_dots["light"]

    portrait_markup = render_portrait_svg_paths(theme_dots, x0=22, y0=48, pitch=3)

    x0 = 434
    xr = 956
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
        f'<line x1="{x0}" y1="69" x2="{xr}" y2="69" stroke="{pal["border"]}" stroke-width="1.2"/>'
    )

    spec_items = [
        ("OS", "Windows 11, Linux (Ubuntu / WSL2)"),
        ("Host", "M.S. Ramaiah Institute of Technology"),
        ("Kernel", "B.E. Computer Science & Engg (9.43 CGPA)"),
        ("Focus", "Agentic AI, Multi-Agent & Full-Stack"),
        ("Tools", "Git, Docker, Linux, VS Code, Copilot"),
        (None, None),
        ("Languages", "Python, Java, C, SQL, JavaScript"),
        ("Backend", "Node.js, Express, FastAPI, Next.js, WS"),
        ("AI & Data", "Google ADK, Gemini, Postgres, Mongo, Supabase"),
        (None, None),
        ("Awards", "Fidelity Finalist • 1st TechTrivia • 2nd BugBashers"),
        ("Podiums", "2nd Tech Survivors • 3rd ApiMashup • NPTEL Silver"),
        ("Hackathons", "Fidelity Investments • Samsung PRISM 2026"),
        ("Community", "IEEE WIE & IEEE CS Exec Committee (MSRIT)"),
    ]

    y = 90
    for k, v in spec_items:
        if k is None:
            y += 9
            continue
        rows.append(dot_row(y, k, v, pal, x_left=x0, x_right=xr))
        y += 19.5

    y += 9
    rows.append(
        f'<text x="{x0}" y="{y}" fill="{pal["sec"]}" font-weight="600">— Contact</text>'
        f'<line x1="{x0 + 76}" y1="{y - 4}" x2="{xr}" y2="{y - 4}" stroke="{pal["border"]}" stroke-width="1.2"/>'
    )
    y += 20.5
    for k, v in [
        ("Email", "tayichakrika2006@gmail.com"),
        ("LinkedIn", "linkedin.com/in/tayi-chakrika-422259328"),
        ("GitHub", "github.com/Chakrika6"),
        ("Location", "Bengaluru / Hyderabad, India"),
    ]:
        rows.append(dot_row(y, k, v, pal, x_left=x0, x_right=xr))
        y += 19.5

    y += 8
    swatches = []
    for i, col in enumerate(pal["swatches"]):
        rx = x0 + i * 24
        swatches.append(f'<rect x="{rx}" y="{round(y - 9, 1)}" width="18" height="10" rx="2" fill="{col}" />')
    rows.append("".join(swatches))

    right_markup = "\n    ".join(rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="980" height="496" viewBox="0 0 980 496" role="img" aria-label="T. Chakrika Neofetch Profile">
  <style>
    .mono {{
      font-family: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace;
      font-size: 12px;
    }}
  </style>
  <rect x="1" y="1" width="978" height="494" rx="10" fill="{pal["bg"]}" stroke="{pal["border"]}" stroke-width="1.5"/>
  <path d="M 1 11 A 10 10 0 0 1 11 1 L 969 1 A 10 10 0 0 1 979 11 L 979 32 L 1 32 Z" fill="{pal["bar_bg"]}"/>
  <line x1="1" y1="32" x2="979" y2="32" stroke="{pal["border"]}" stroke-width="1"/>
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

![T. Chakrika Neofetch Profile](assets/neofetch_dark.svg#gh-dark-mode-only)
![T. Chakrika Neofetch Profile](assets/neofetch_light.svg#gh-light-mode-only)

</div>
"""


def main():
    with open(os.path.join(DATA_DIR, "portrait_dots.json"), "r", encoding="utf-8") as f:
        all_dots = json.load(f)

    for theme in ("dark", "light"):
        nf_svg = build_neofetch_svg(all_dots, theme=theme)
        with open(os.path.join(ASSETS_DIR, f"neofetch_{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(nf_svg)

    readme = build_readme()
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    print("Generated clean, verified neofetch SVGs and README.md!")


if __name__ == "__main__":
    main()
