from __future__ import annotations

import html
import json
import os
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
USER = "parasattt"

# Canvas & typography layout constants (all dimensions in SVG user units / px)
WIDTH = 880
HEIGHT = 544
RADIUS = 12
TITLEBAR_H = 36

ASCII_X = 34
ASCII_TOP_Y = 104
ASCII_FONT_SIZE = 11.6
ASCII_LINE_HEIGHT = 12.6

DIVIDER_X = 414

INFO_X = 439
INFO_FONT_SIZE = 13.5
HEADER_FONT_SIZE = 16.5
COL_CHARS = 50
ROW_STEP = 23
SECTION_GAP = 34

FONT_STACK = (
    "Menlo, 'Cascadia Mono', 'Liberation Mono', 'DejaVu Sans Mono', "
    "ui-monospace, Consolas, monospace"
)

# Color tokens (dark minimalist terminal aesthetic compatible with GitHub light & dark themes)
COLORS = {
    "bg": "#11161d",
    "titlebar": "#161c24",
    "border": "#30363d",
    "hairline": "#242b35",
    "title_text": "#7d8590",
    "ascii": "#c9d1d9",
    "user": "#79c0ff",
    "at": "#6e7681",
    "host": "#7ee787",
    "heading": "#e6edf3",
    "rule": "#363e4a",
    "key": "#ffa657",
    "dots": "#48515e",
    "value": "#a5d6ff",
    "stat_value": "#e6edf3",
    "prompt": "#7ee787",
    "motto": "#98a2ae",
    "dot_red": "#ff5f56",
    "dot_yellow": "#ffbd2e",
    "dot_green": "#27c93f",
}

PROFILE_ROWS = [
    ("Name", "Parassat Dauletbai"),
    ("Role", "iOS Developer"),
    ("OS", "macOS"),
    ("Languages", "Swift, Java, Python"),
    ("IDE", "Xcode, VS Code"),
    ("Tools", "Git, GitHub"),
    ("Interests", "AI, Gaming, Football"),
]

CONTACT_ROWS = [
    ("Email", "parasat.dauetbai@gmail.com"),
    ("Phone", "87713823520"),
    ("LinkedIn", "parassat-dauletbai-6953bb390"),
]

MOTTO = "always learning, always building."


def _ssl_context() -> ssl.SSLContext:
    """Return an SSL context that works on both Ubuntu Actions and macOS Python."""
    try:
        import certifi  # type: ignore[import-not-found]

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def github_api(path: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme",
    }
    token = os.getenv("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30, context=_ssl_context()) as response:
        return json.load(response)


def fetch_stats() -> tuple[str, str, str]:
    profile = github_api(f"/users/{USER}")
    assert isinstance(profile, dict)

    repos: list[dict] = []
    page = 1
    while True:
        batch = github_api(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
        assert isinstance(batch, list)
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    public_repos = f"{int(profile['public_repos']):,}"
    followers = f"{int(profile['followers']):,}"
    stars = f"{sum(int(repo.get('stargazers_count', 0)) for repo in repos):,}"
    return public_repos, followers, stars


def _nb(text: str) -> str:
    """Escape XML entities and replace spaces with NBSP so every SVG renderer preserves alignment."""
    return html.escape(text, quote=False).replace(" ", "&#160;")


def _format_kv_row(y: float, label: str, value: str, value_class: str = "val") -> str:
    dots_count = max(2, COL_CHARS - len(label) - len(value) - 2)
    dots = f" {'·' * dots_count} "
    return (
        f'    <text x="{INFO_X}" y="{y:.1f}" class="row">'
        f'<tspan class="key">{_nb(label)}</tspan>'
        f'<tspan class="dots">{_nb(dots)}</tspan>'
        f'<tspan class="{value_class}">{_nb(value)}</tspan>'
        f"</text>"
    )


def _format_section_heading(y: float, title: str) -> str:
    rule_len = max(4, COL_CHARS - len(title) - 1)
    rule = f" {'─' * rule_len}"
    return (
        f'    <text x="{INFO_X}" y="{y:.1f}" class="row">'
        f'<tspan class="heading">{_nb(title)}</tspan>'
        f'<tspan class="rule">{_nb(rule)}</tspan>'
        f"</text>"
    )


def render_svg(avatar_lines: list[str], repos: str, followers: str, stars: str) -> str:
    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
        f'aria-label="Parassat Dauletbai — iOS Developer terminal profile">',
        "  <defs>",
        f'    <clipPath id="card-clip">',
        f'      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="{RADIUS}"/>',
        "    </clipPath>",
        "  </defs>",
        "  <style>",
        "    text {",
        f"      font-family: {FONT_STACK};",
        "      white-space: pre;",
        "    }",
        f"    .title {{ fill: {COLORS['title_text']}; font-size: 12px; font-weight: 500; }}",
        f"    .ascii {{ fill: {COLORS['ascii']}; font-size: {ASCII_FONT_SIZE}px; }}",
        f"    .header {{ font-size: {HEADER_FONT_SIZE}px; font-weight: 700; }}",
        f"    .user {{ fill: {COLORS['user']}; }}",
        f"    .at {{ fill: {COLORS['at']}; font-weight: 400; }}",
        f"    .host {{ fill: {COLORS['host']}; }}",
        f"    .row {{ font-size: {INFO_FONT_SIZE}px; }}",
        f"    .heading {{ fill: {COLORS['heading']}; font-weight: 600; }}",
        f"    .rule {{ fill: {COLORS['rule']}; }}",
        f"    .key {{ fill: {COLORS['key']}; font-weight: 500; }}",
        f"    .dots {{ fill: {COLORS['dots']}; }}",
        f"    .val {{ fill: {COLORS['value']}; }}",
        f"    .stat {{ fill: {COLORS['stat_value']}; font-weight: 600; }}",
        f"    .prompt {{ fill: {COLORS['prompt']}; font-weight: 700; }}",
        f"    .motto {{ fill: {COLORS['motto']}; }}",
        "  </style>",
        "",
        "  <!-- Terminal card surface & subtle header chrome -->",
        '  <g clip-path="url(#card-clip)">',
        f'    <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="{COLORS["bg"]}"/>',
        f'    <rect x="0" y="0" width="{WIDTH}" height="{TITLEBAR_H}" fill="{COLORS["titlebar"]}"/>',
        f'    <line x1="0" y1="{TITLEBAR_H + 0.5}" x2="{WIDTH}" y2="{TITLEBAR_H + 0.5}" '
        f'stroke="{COLORS["hairline"]}" stroke-width="1"/>',
        f'    <circle cx="20" cy="18" r="5" fill="{COLORS["dot_red"]}" fill-opacity="0.85"/>',
        f'    <circle cx="38" cy="18" r="5" fill="{COLORS["dot_yellow"]}" fill-opacity="0.85"/>',
        f'    <circle cx="56" cy="18" r="5" fill="{COLORS["dot_green"]}" fill-opacity="0.85"/>',
        f'    <text x="{WIDTH / 2:.0f}" y="22" text-anchor="middle" class="title">{_nb(f"{USER} — zsh")}</text>',
        "  </g>",
        f'  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" '
        f'rx="{RADIUS - 0.5}" fill="none" stroke="{COLORS["border"]}" stroke-width="1"/>',
        "",
        "  <!-- Subtle column separator -->",
        f'  <line x1="{DIVIDER_X}.5" y1="66" x2="{DIVIDER_X}.5" y2="512" '
        f'stroke="{COLORS["hairline"]}" stroke-width="1"/>',
        "",
        "  <!-- Left column: ASCII portrait -->",
        f'  <g font-family="{FONT_STACK}" xml:space="preserve">',
    ]

    for idx, line in enumerate(avatar_lines):
        y = ASCII_TOP_Y + idx * ASCII_LINE_HEIGHT
        parts.append(f'    <text x="{ASCII_X}" y="{y:.1f}" class="ascii">{_nb(line)}</text>')

    parts.extend(
        [
            "  </g>",
            "",
            "  <!-- Right column: Developer profile -->",
            f'  <g font-family="{FONT_STACK}" xml:space="preserve">',
        ]
    )

    # Header
    y = 82.0
    parts.append(
        f'    <text x="{INFO_X}" y="{y:.1f}" class="header">'
        f'<tspan class="user">{_nb(USER)}</tspan>'
        f'<tspan class="at">@</tspan>'
        f'<tspan class="host">github</tspan>'
        f"</text>"
    )
    y += 19.0
    parts.append(
        f'    <text x="{INFO_X}" y="{y:.1f}" class="row">'
        f'<tspan class="rule">{_nb("─" * COL_CHARS)}</tspan>'
        f"</text>"
    )

    # Core profile section
    y += 25.0
    for idx, (label, value) in enumerate(PROFILE_ROWS):
        parts.append(_format_kv_row(y + idx * ROW_STEP, label, value))

    # Contact section
    y = y + (len(PROFILE_ROWS) - 1) * ROW_STEP + SECTION_GAP
    parts.append(_format_section_heading(y, "Contact"))
    y += 25.0
    for idx, (label, value) in enumerate(CONTACT_ROWS):
        parts.append(_format_kv_row(y + idx * ROW_STEP, label, value))

    # GitHub Stats section
    y = y + (len(CONTACT_ROWS) - 1) * ROW_STEP + SECTION_GAP
    parts.append(_format_section_heading(y, "GitHub Stats"))
    y += 25.0
    stats_rows = [
        ("Public repositories", repos),
        ("Stars", stars),
        ("Followers", followers),
    ]
    for idx, (label, value) in enumerate(stats_rows):
        parts.append(_format_kv_row(y + idx * ROW_STEP, label, value, value_class="stat"))

    # Footer shell prompt
    y = y + (len(stats_rows) - 1) * ROW_STEP + 35.0
    parts.append(
        f'    <text x="{INFO_X}" y="{y:.1f}" class="row">'
        f'<tspan class="prompt">{_nb("$ ")}</tspan>'
        f'<tspan class="motto">{_nb(MOTTO)}</tspan>'
        f"</text>"
    )

    parts.extend(
        [
            "  </g>",
            "</svg>",
            "",
        ]
    )
    return "\n".join(parts)


def main() -> None:
    try:
        repos, followers, stars = fetch_stats()
    except Exception:
        if os.getenv("GITHUB_ACTIONS"):
            raise
        repos = followers = stars = "Pending"

    avatar_lines = (ROOT / "avatar.txt").read_text(encoding="utf-8").splitlines()
    svg = render_svg(avatar_lines, repos=repos, followers=followers, stars=stars)
    (ROOT / "profile.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
