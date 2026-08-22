#!/usr/bin/env python3
"""Generate the animated SVG assets for the profile README.

Everything is deterministic (seeded RNG) and self-contained: no external
images, fonts, or services. Animations are SMIL, which survives GitHub's
camo proxy because they are plain attributes on repo-hosted SVG files.
"""

import random
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ASSETS.mkdir(exist_ok=True)

MONO = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
SANS = "'Segoe UI',Helvetica,Arial,sans-serif"

# GitHub-dark palette
BG = "#0a0c10"
PANEL = "#0d1117"
BORDER = "#21262d"
MUTED = "#8b949e"
FAINT = "#6e7681"
BLUE = "#58a6ff"
GREEN = "#3fb950"
GREEN_BRIGHT = "#7ee787"
ORANGE = "#f0883e"
PURPLE = "#bc8cff"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------------------
# header.svg : name, cycling role line, twinkling contribution grid
# ---------------------------------------------------------------------------
def build_header() -> str:
    rng = random.Random(42)

    roles = [
        "reinforcement learning",
        "systems code",
        "native macOS apps",
        "competitive programming",
    ]
    cycle = 12.0
    slot = cycle / len(roles)
    role_texts = []
    for i, role in enumerate(roles):
        role_texts.append(
            f'<text class="role" x="70" y="176" opacity="0"><tspan fill="{GREEN_BRIGHT}">&gt; </tspan>'
            f'{esc(role)}<animate attributeName="opacity" dur="{cycle}s" begin="{i * slot:g}s" '
            f'values="0;1;1;0;0" keyTimes="0;0.05;0.22;0.27;1" repeatCount="indefinite"/></text>'
        )

    # contribution-style grid: 7 rows x 26 cols, some cells lit, a few twinkle
    greens = ["#0e4429", "#006d32", "#26a641", "#39d353"]
    weights = [34, 30, 22, 14]
    cells = []
    twinkles = []
    cols, rows = 26, 7
    gx, gy, cell, gap = 556, 92, 9, 3
    for r in range(rows):
        for c in range(cols):
            x = gx + c * (cell + gap)
            y = gy + r * (cell + gap)
            roll = rng.random()
            if roll < 0.40:
                fill = BG_CELL = "#161b22"
            else:
                fill = rng.choices(greens, weights)[0]
            cell_svg = f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fill}"/>'
            if roll >= 0.40 and rng.random() < 0.16:
                dur = rng.uniform(3.5, 8.0)
                begin = rng.uniform(0, dur)
                cell_svg = (
                    f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fill}">'
                    f'<animate attributeName="fill" values="{fill};#39d353;{fill}" '
                    f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/></rect>'
                )
                twinkles.append(cell_svg)
            else:
                cells.append(cell_svg)

    grid_svg = "".join(cells) + "".join(twinkles)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" role="img" aria-label="Yashashwi Singhania">
  <defs>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#141920" stroke-width="1"/>
    </pattern>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{BG}"/>
      <stop offset="1" stop-color="#0d1117"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
  </style>

  <rect width="900" height="300" fill="url(#fade)"/>
  <rect width="900" height="300" fill="url(#grid)"/>
  <rect x="0.5" y="0.5" width="899" height="299" rx="12" fill="none" stroke="{BORDER}"/>

  <!-- accent tick -->
  <rect x="48" y="72" width="26" height="4" rx="2" fill="{BLUE}">
    <animate attributeName="width" values="26;46;26" dur="4s" repeatCount="indefinite"/>
  </rect>

  <text x="48" y="126" font-size="42" font-weight="650" letter-spacing="-0.5" fill="#e6edf3">Yashashwi Singhania</text>
  <text x="49" y="152" font-size="14" fill="{FAINT}" class="mono">github.com/yashashwi-s</text>

  {''.join(role_texts)}

  <!-- live status -->
  <circle cx="54" cy="246" r="4.5" fill="{GREEN}">
    <animate attributeName="opacity" values="1;0.25;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="68" y="251" font-size="13.5" fill="{MUTED}">shipping something, most likely</text>

  <!-- contribution grid -->
  {grid_svg}
  <text x="866" y="82" text-anchor="end" font-size="11" fill="{FAINT}" class="mono">commits, more or less</text>
</svg>
'''


# ---------------------------------------------------------------------------
# terminal.svg : fake zsh window with a typing loop
# ---------------------------------------------------------------------------
def build_terminal() -> str:
    phrases = [
        ("brew install --cask arras", BLUE),
        ("python train.py --algo dqn --env FFA-Pacman", GREEN_BRIGHT),
        ("lathe eval --suite v2 --gates strict", PURPLE),
    ]
    cycle = 12.0
    slot = cycle / len(phrases)
    char_w = 7.85  # approx advance of 13px SF Mono
    px, py = 56, 168  # baseline of typing line

    typed = []
    for i, (cmd, color) in enumerate(phrases):
        x_end = px + len("$ ") * char_w + len(cmd) * char_w + 6
        typed.append(
            f'<g opacity="0"><text class="mono" font-size="13" x="{px}" y="{py}">'
            f'<tspan fill="{GREEN_BRIGHT}">$ </tspan><tspan fill="{color}">{esc(cmd)}</tspan></text>'
            f'<rect x="{x_end:.1f}" y="{py - 11}" width="7.5" height="14" fill="#c9d1d9">'
            f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" calcMode="discrete" '
            f'dur="1.1s" repeatCount="indefinite"/></rect>'
            f'<animate attributeName="opacity" dur="{cycle:g}s" begin="{i * slot:g}s" '
            f'values="0;1;1;0;0" keyTimes="0;0.05;0.22;0.27;1" repeatCount="indefinite"/></g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="220" viewBox="0 0 900 220" role="img" aria-label="terminal">
  <style>
    text {{ font-family: {MONO}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
  <rect width="900" height="220" fill="{BG}"/>
  <rect x="30" y="18" width="840" height="184" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
  <rect x="31" y="19" width="838" height="34" rx="9" fill="#161b22"/>

  <circle cx="54" cy="36" r="6" fill="#ff5f57"/>
  <circle cx="73" cy="36" r="6" fill="#febc2e"/>
  <circle cx="92" cy="36" r="6" fill="#28c840"/>
  <text x="450" y="40" text-anchor="middle" font-size="12" fill="{FAINT}">yashashwi@iitbhu: ~/code</text>
  <line x1="31" y1="53" x2="869" y2="53" stroke="{BORDER}"/>

  <text class="mono" font-size="13" x="56" y="82"><tspan fill="{GREEN_BRIGHT}">$ </tspan><tspan fill="#c9d1d9">whoami</tspan></text>
  <text class="mono" font-size="13" x="76" y="103" fill="{MUTED}">yashashwi · iit (bhu) varanasi · dual degree 2028</text>

  <text class="mono" font-size="13" x="56" y="130"><tspan fill="{GREEN_BRIGHT}">$ </tspan><tspan fill="#c9d1d9">ls interests/</tspan></text>
  <text class="mono" font-size="13" x="76" y="151"><tspan fill="{BLUE}">rl/</tspan><tspan fill="{MUTED}">  </tspan><tspan fill="{BLUE}">systems/</tspan><tspan fill="{MUTED}">  </tspan><tspan fill="{BLUE}">macos-apps/</tspan><tspan fill="{MUTED}">  </tspan><tspan fill="{BLUE}">cp/</tspan></text>

  {typed}
</svg>
'''


# ---------------------------------------------------------------------------
# wave.svg : two drifting sine strokes, loops seamlessly
# ---------------------------------------------------------------------------
def build_wave() -> str:
    import math

    w, h = 900, 56
    amp, period = 9.0, 150.0
    span = w + 2 * period  # draw extra so translation never exposes edges

    def sine_points(phase: float, step: float = 6.0) -> str:
        pts = []
        n = int(span / step)
        for i in range(n + 1):
            x = i * step
            y = h / 2 + amp * math.sin((x / period + phase) * 2 * math.pi)
            pts.append(f"{x:.1f},{y:.1f}")
        return " ".join(pts)

    p1 = sine_points(0.0)
    p2 = sine_points(0.18)
    p3 = sine_points(-0.12)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="56" viewBox="0 0 900 56" role="img" aria-label="wave divider">
  <defs>
    <clipPath id="clip"><rect width="900" height="56" rx="8"/></clipPath>
  </defs>
  <g clip-path="url(#clip)">
    <polyline points="{p1}" fill="none" stroke="{BLUE}" stroke-width="1.4" opacity="0.45">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="{-period} 0" dur="7s" repeatCount="indefinite"/>
    </polyline>
    <polyline points="{p2}" fill="none" stroke="{GREEN}" stroke-width="1.1" opacity="0.30">
      <animateTransform attributeName="transform" type="translate" from="{-period} 0" to="0 0" dur="11s" repeatCount="indefinite"/>
    </polyline>
    <polyline points="{p3}" fill="none" stroke="{PURPLE}" stroke-width="0.9" opacity="0.22">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="{-period} 0" dur="15s" repeatCount="indefinite"/>
    </polyline>
  </g>
</svg>
'''


if __name__ == "__main__":
    (ASSETS / "header.svg").write_text(build_header())
    (ASSETS / "terminal.svg").write_text(build_terminal())
    (ASSETS / "wave.svg").write_text(build_wave())
    print("wrote:", ", ".join(sorted(p.name for p in ASSETS.glob("*.svg"))))
