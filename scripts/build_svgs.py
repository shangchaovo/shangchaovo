#!/usr/bin/env python3
"""Generate dual-theme (dark & light) bespoke SVGs for @shangchaovo GitHub profile README.

Design system: "Studio Desk x Live Market Terminal"
Synced to chaestblog's Liquid Glass palette and GitHub #0d1117 / #ffffff canvases.
Uses Python stdlib only and native SVG primitives only (GitHub <img> safe).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

FONT_SANS = (
    '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", '
    '"Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif'
)
FONT_MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'


@dataclass(frozen=True)
class Theme:
    name: str
    canvas: str
    # Drafting grid & atmosphere
    grid_major: str
    grid_minor: str
    lamp_core: str
    lamp_core_op: float
    lamp_mid: str
    lamp_mid_op: float
    accent_glow: str
    accent_glow_op: float
    mint_glow: str
    mint_glow_op: float
    # Liquid Glass card surface
    card_top: str
    card_bot: str
    card_op: float
    card_border: str
    card_rim: str
    card_rim_op: float
    card_inner_stroke: str
    card_shadow_color: str
    card_shadow_op: float
    # Glass pills / chips
    pill_top: str
    pill_bot: str
    pill_border: str
    pill_rim: str
    pill_rim_op: float
    # Hairlines & ticks
    divider: str
    ruler_major: str
    ruler_minor: str
    crosshair: str
    # Typography
    ink: str
    sub: str
    cn_sub: str
    muted: str
    # Semantic accents
    accent: str
    mint: str
    amber: str
    rose: str
    # Telemetry chart & subtle engravings
    chart_grid: str
    chart_area_top_op: float
    chart_area_bot_op: float
    sheen_color: str
    sheen_op: float
    badge_bg: str
    badge_border: str
    engrave_op: float


THEMES: dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        canvas="#0d1117",
        grid_major="rgba(255,255,255,0.055)",
        grid_minor="rgba(255,255,255,0.022)",
        lamp_core="#8cbaff",
        lamp_core_op=0.14,
        lamp_mid="#8ed5ba",
        lamp_mid_op=0.055,
        accent_glow="#8cbaff",
        accent_glow_op=0.10,
        mint_glow="#8ed5ba",
        mint_glow_op=0.11,
        card_top="#19212d",
        card_bot="#11161f",
        card_op=0.93,
        card_border="#2a3547",
        card_rim="#ffffff",
        card_rim_op=0.36,
        card_inner_stroke="rgba(255,255,255,0.06)",
        card_shadow_color="#000000",
        card_shadow_op=0.46,
        pill_top="#1a222f",
        pill_bot="#131922",
        pill_border="#293446",
        pill_rim="#ffffff",
        pill_rim_op=0.22,
        divider="rgba(255,255,255,0.085)",
        ruler_major="rgba(255,255,255,0.26)",
        ruler_minor="rgba(255,255,255,0.12)",
        crosshair="rgba(255,255,255,0.22)",
        ink="#f2f4f8",
        sub="#c1cad7",
        cn_sub="#9aa5b6",
        muted="#7e8898",
        accent="#8cbaff",
        mint="#8ed5ba",
        amber="#d6b87c",
        rose="#e59caa",
        chart_grid="rgba(255,255,255,0.075)",
        chart_area_top_op=0.24,
        chart_area_bot_op=0.0,
        sheen_color="#ffffff",
        sheen_op=0.13,
        badge_bg="rgba(142,213,186,0.12)",
        badge_border="rgba(142,213,186,0.34)",
        engrave_op=0.26,
    ),
    "light": Theme(
        name="light",
        canvas="#ffffff",
        grid_major="rgba(23,23,23,0.052)",
        grid_minor="rgba(23,23,23,0.022)",
        lamp_core="#2563dc",
        lamp_core_op=0.075,
        lamp_mid="#238275",
        lamp_mid_op=0.048,
        accent_glow="#2563dc",
        accent_glow_op=0.065,
        mint_glow="#238275",
        mint_glow_op=0.07,
        card_top="#ffffff",
        card_bot="#f4f6fa",
        card_op=0.96,
        card_border="#dbe2ec",
        card_rim="#ffffff",
        card_rim_op=0.98,
        card_inner_stroke="rgba(255,255,255,0.88)",
        card_shadow_color="#0f172a",
        card_shadow_op=0.09,
        pill_top="#ffffff",
        pill_bot="#f3f6fa",
        pill_border="#dae1eb",
        pill_rim="#ffffff",
        pill_rim_op=0.95,
        divider="rgba(15,23,42,0.085)",
        ruler_major="rgba(23,23,23,0.22)",
        ruler_minor="rgba(23,23,23,0.10)",
        crosshair="rgba(23,23,23,0.20)",
        ink="#171717",
        sub="#3f4650",
        cn_sub="#58616e",
        muted="#696969",
        accent="#2563dc",
        mint="#238275",
        amber="#a97a2f",
        rose="#b45661",
        chart_grid="rgba(15,23,42,0.075)",
        chart_area_top_op=0.18,
        chart_area_bot_op=0.0,
        sheen_color="#ffffff",
        sheen_op=0.70,
        badge_bg="rgba(35,130,117,0.09)",
        badge_border="rgba(35,130,117,0.28)",
        engrave_op=0.22,
    ),
}


# Single source of truth for all copy across themes
HERO_COPY = {
    "eyebrow": "STUDIO DESK  ·  @SHANGCHAOVO",
    "name": "Chase Xie",
    "en_role": "Indie Builder & Multi-Market Trader",
    "cn_line": "独立开发者 · 交易者 — 做行情终端、AI 研究工作台和 macOS 小应用",
    "pills": [
        ("A股 · 美港股 AI 算力", "mint", 142),
        ("Crypto 衍生品", "amber", 114),
        ("Zero-build · Edge · macOS", "accent", 184),
    ],
    "telemetry_title": "DESK TELEMETRY",
    "telemetry_badge": "LIVE",
    "metric_1_val": "12/12",
    "metric_1_label": "LIVE SITES",
    "metric_2_val": "2.7k+",
    "metric_2_label": "CONTRIBUTIONS / YR",
    "stack_label": "STACK",
    "stack_items": ["MCP", "EDGE", "MAC"],
}

CRAFT_COPY = {
    "left": {
        "index": "01",
        "title": "Market Focus",
        "cn_tag": "市场方向",
        "accent_key": "mint",
        # Row 1: 56 + 8 + 142 = 206px | Row 2: 116 + 8 + 82 = 206px
        "rows": [
            [
                ("A股", "mint", 56),
                ("美港股 AI 算力/HBM", "accent", 142),
            ],
            [
                ("加密永续与期权", "amber", 116),
                ("预测市场", "rose", 82),
            ],
        ],
    },
    "right": {
        "index": "02",
        "title": "Engineering Craft",
        "cn_tag": "技术栈",
        "accent_key": "accent",
        # Row 1: 150 + 8 + 178 = 336px | Row 2: 144 + 8 + 74 + 8 + 102 = 336px
        "rows": [
            [
                ("Zero-build Vanilla JS", "accent", 150),
                ("Cloudflare Pages/Workers", "mint", 178),
            ],
            [
                ("macOS Swift/Cocoa", "amber", 144),
                ("Python", "rose", 74),
                ("MCP Agents", "accent", 102),
            ],
        ],
    },
}

FOOTER_COPY = {
    "signoff": "CRAFTED ON MACOS & CLOUDFLARE EDGE  ·  @SHANGCHAOVO",
}


def color_for(t: Theme, key: str) -> str:
    return getattr(t, key)


def catmull_rom_path(points: list[tuple[float, float]]) -> str:
    """Build a smooth cubic Bezier path through control points."""
    if len(points) < 2:
        return ""
    parts = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    for i in range(len(points) - 1):
        p0 = points[max(i - 1, 0)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        parts.append(
            f"C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}"
        )
    return " ".join(parts)


def approx_curve_length(points: list[tuple[float, float]]) -> int:
    total = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        total += math.hypot(x2 - x1, y2 - y1)
    return int(math.ceil(total * 1.12))


def render_pill(
    t: Theme,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    dot_color: str,
    grad_id: str,
    rim_id: str,
    font_size: float = 11.0,
) -> str:
    r = h / 2.0
    cy = y + h / 2.0
    dot_cx = x + 12.5
    text_x = x + 21.5
    text_y = cy + font_size * 0.35
    return (
        f'<g>'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" '
        f'fill="url(#{grad_id})" stroke="{t.pill_border}" stroke-width="1"/>'
        f'<line x1="{x + r:.1f}" y1="{y + 0.8:.1f}" x2="{x + w - r:.1f}" y2="{y + 0.8:.1f}" '
        f'stroke="url(#{rim_id})" stroke-width="1" stroke-linecap="round"/>'
        f'<circle cx="{dot_cx:.1f}" cy="{cy:.1f}" r="2.6" fill="{dot_color}"/>'
        f'<text x="{text_x:.1f}" y="{text_y:.1f}" class="pill-text">{escape(label)}</text>'
        f'</g>'
    )


def render_crosshair(cx: float, cy: float, size: float, stroke: str) -> str:
    return (
        f'<g stroke="{stroke}" stroke-width="1" stroke-linecap="round">'
        f'<line x1="{cx - size:.1f}" y1="{cy:.1f}" x2="{cx + size:.1f}" y2="{cy:.1f}"/>'
        f'<line x1="{cx:.1f}" y1="{cy - size:.1f}" x2="{cx:.1f}" y2="{cy + size:.1f}"/>'
        f'</g>'
    )


def build_hero(t: Theme) -> str:
    # Layout coordinates inside 900x260
    card_x, card_y, card_w, card_h, card_r = 548.0, 20.0, 330.0, 220.0, 18.0
    pad_x = 20.0
    inner_x = card_x + pad_x
    inner_w = card_w - 2 * pad_x

    # Market telemetry curve points inside card (chart box: y=58..128)
    chart_top = 58.0
    chart_bot = 128.0
    chart_left = inner_x + 2.0
    chart_right = inner_x + inner_w - 8.0
    raw_series = [
        (0.00, 0.80),
        (0.08, 0.72),
        (0.16, 0.77),
        (0.25, 0.61),
        (0.34, 0.66),
        (0.43, 0.49),
        (0.52, 0.54),
        (0.61, 0.37),
        (0.70, 0.43),
        (0.79, 0.25),
        (0.88, 0.29),
        (0.95, 0.16),
        (1.00, 0.13),
    ]
    pts = [
        (chart_left + rx * (chart_right - chart_left), chart_top + ry * (chart_bot - chart_top))
        for rx, ry in raw_series
    ]
    curve_d = catmull_rom_path(pts)
    area_d = f"{curve_d} L {pts[-1][0]:.1f} {chart_bot:.1f} L {pts[0][0]:.1f} {chart_bot:.1f} Z"
    curve_len = approx_curve_length(pts)
    end_x, end_y = pts[-1]

    # Subtle inflection markers along the curve
    pivot_pts = [pts[3], pts[7], pts[9]]
    pivots_svg = "\n    ".join(
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.1" fill="{t.card_top}" '
        f'stroke="{t.mint if idx > 0 else t.accent}" stroke-width="1.3" opacity="0.85"/>'
        for idx, (px, py) in enumerate(pivot_pts)
    )

    # Subtle chart grid lines
    chart_hlines = [chart_top + (chart_bot - chart_top) * f for f in (0.18, 0.54, 0.90)]
    chart_vlines = [chart_left + (chart_right - chart_left) * f for f in (0.25, 0.50, 0.75)]
    chart_grid_svg = "\n    ".join(
        [
            f'<line x1="{chart_left:.1f}" y1="{gy:.1f}" x2="{chart_right + 6:.1f}" y2="{gy:.1f}" '
            f'stroke="{t.chart_grid}" stroke-width="1" stroke-dasharray="2 4"/>'
            for gy in chart_hlines
        ]
        + [
            f'<line x1="{gx:.1f}" y1="{chart_top:.1f}" x2="{gx:.1f}" y2="{chart_bot:.1f}" '
            f'stroke="{t.chart_grid}" stroke-width="1"/>'
            for gx in chart_vlines
        ]
    )

    # Render 3 left-side glass pills
    pill_parts = []
    px = 24.0
    pill_y = 192.0
    pill_h = 28.0
    for label, ckey, pw in HERO_COPY["pills"]:
        pill_parts.append(
            render_pill(
                t=t,
                x=px,
                y=pill_y,
                w=pw,
                h=pill_h,
                label=label,
                dot_color=color_for(t, ckey),
                grad_id="pillGrad",
                rim_id="pillRim",
                font_size=11.0,
            )
        )
        px += pw + 8.0
    pills_svg = "\n  ".join(pill_parts)

    # Metric coordinates inside card
    div1_y = 138.0
    mid_col_x = card_x + card_w / 2.0 - 4.0
    div2_y = 194.0
    stack_y = 219.0
    stack_items = HERO_COPY["stack_items"]
    stack_colors = [t.accent, t.mint, t.amber]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 260" width="900" height="260" role="img" aria-label="Chase Xie (@shangchaovo) — Studio Desk and Live Market Terminal">
  <title>Chase Xie (@shangchaovo) — Indie Builder &amp; Multi-Market Trader</title>
  <defs>
    <!-- Architectural drafting grid (16px minor / 64px major) -->
    <pattern id="gridMinor" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="{t.grid_minor}" stroke-width="1"/>
    </pattern>
    <pattern id="gridMajor" width="64" height="64" patternUnits="userSpaceOnUse">
      <rect width="64" height="64" fill="url(#gridMinor)"/>
      <path d="M 64 0 L 0 0 0 64" fill="none" stroke="{t.grid_major}" stroke-width="1"/>
    </pattern>

    <!-- Left subtle drafting scale pattern (16px minor / 64px major) -->
    <pattern id="leftTicks" x="24" y="238" width="64" height="8" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="0" y2="6" stroke="{t.ruler_major}" stroke-width="1"/>
      <line x1="16" y1="3" x2="16" y2="6" stroke="{t.ruler_minor}" stroke-width="1"/>
      <line x1="32" y1="3" x2="32" y2="6" stroke="{t.ruler_minor}" stroke-width="1"/>
      <line x1="48" y1="3" x2="48" y2="6" stroke="{t.ruler_minor}" stroke-width="1"/>
    </pattern>

    <!-- True 4-edge feathered masks so atmosphere + grid dissolve invisibly into canvas -->
    <linearGradient id="featherHGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="9%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="91%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="featherH">
      <rect width="900" height="260" fill="url(#featherHGrad)"/>
    </mask>
    <linearGradient id="featherVGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="16%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="84%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="featherV">
      <rect width="900" height="260" fill="url(#featherVGrad)"/>
    </mask>

    <!-- Horizontal fade mask for left bottom drafting ticks -->
    <linearGradient id="tickFadeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="10%" stop-color="#ffffff" stop-opacity="0.9"/>
      <stop offset="82%" stop-color="#ffffff" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="tickFade">
      <rect x="20" y="236" width="496" height="12" fill="url(#tickFadeGrad)"/>
    </mask>

    <!-- Studio desk-lamp ambient wash (contained cleanly inside 4-edge feather masks) -->
    <radialGradient id="lampWash" cx="72%" cy="28%" r="44%">
      <stop offset="0%" stop-color="{t.lamp_core}" stop-opacity="{t.lamp_core_op}"/>
      <stop offset="48%" stop-color="{t.lamp_mid}" stop-opacity="{t.lamp_mid_op}"/>
      <stop offset="100%" stop-color="{t.lamp_core}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="leftGlow" cx="20%" cy="38%" r="34%">
      <stop offset="0%" stop-color="{t.mint_glow}" stop-opacity="{t.mint_glow_op}"/>
      <stop offset="100%" stop-color="{t.mint_glow}" stop-opacity="0"/>
    </radialGradient>

    <!-- Liquid Glass surface & rim catchlights -->
    <linearGradient id="cardGrad" x1="0%" y1="0%" x2="14%" y2="100%">
      <stop offset="0%" stop-color="{t.card_top}" stop-opacity="{t.card_op}"/>
      <stop offset="100%" stop-color="{t.card_bot}" stop-opacity="{t.card_op}"/>
    </linearGradient>
    <linearGradient id="cardRim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.card_rim}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{t.card_rim}" stop-opacity="{t.card_rim_op}"/>
      <stop offset="82%" stop-color="{t.card_rim}" stop-opacity="{t.card_rim_op}"/>
      <stop offset="100%" stop-color="{t.card_rim}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="pillGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t.pill_top}"/>
      <stop offset="100%" stop-color="{t.pill_bot}"/>
    </linearGradient>
    <linearGradient id="pillRim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.pill_rim}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t.pill_rim}" stop-opacity="{t.pill_rim_op}"/>
      <stop offset="78%" stop-color="{t.pill_rim}" stop-opacity="{t.pill_rim_op}"/>
      <stop offset="100%" stop-color="{t.pill_rim}" stop-opacity="0"/>
    </linearGradient>

    <!-- Telemetry curve gradients -->
    <linearGradient id="curveStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.accent}"/>
      <stop offset="56%" stop-color="{t.mint}"/>
      <stop offset="100%" stop-color="{t.mint}"/>
    </linearGradient>
    <linearGradient id="curveArea" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t.mint}" stop-opacity="{t.chart_area_top_op}"/>
      <stop offset="100%" stop-color="{t.mint}" stop-opacity="{t.chart_area_bot_op}"/>
    </linearGradient>

    <!-- Soft Liquid Glass elevation shadow -->
    <filter id="glassShadow" x="-12%" y="-14%" width="124%" height="136%">
      <feDropShadow dx="0" dy="10" stdDeviation="11" flood-color="{t.card_shadow_color}" flood-opacity="{t.card_shadow_op}"/>
    </filter>

    <!-- Gentle ambient sheen sweep clipped inside telemetry card -->
    <clipPath id="cardClip">
      <rect x="{card_x:.1f}" y="{card_y:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="{card_r:.1f}"/>
    </clipPath>
    <linearGradient id="sheenGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.sheen_color}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t.sheen_color}" stop-opacity="{t.sheen_op}"/>
      <stop offset="100%" stop-color="{t.sheen_color}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <style>
    .name, .en-role, .cn-line, .pill-text {{ font-family: {FONT_SANS}; }}
    .eyebrow, .card-kicker, .badge-text, .metric-val, .metric-label, .stack-k, .stack-v {{ font-family: {FONT_MONO}; }}
    .eyebrow {{
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 1.5px;
      fill: {t.muted};
    }}
    .name {{
      font-size: 38px;
      font-weight: 700;
      letter-spacing: -0.9px;
      fill: {t.ink};
    }}
    .en-role {{
      font-size: 15.5px;
      font-weight: 500;
      letter-spacing: -0.1px;
      fill: {t.sub};
    }}
    .cn-line {{
      font-size: 13.2px;
      font-weight: 400;
      fill: {t.cn_sub};
    }}
    .pill-text {{
      font-size: 11px;
      font-weight: 500;
      fill: {t.sub};
    }}
    .card-kicker {{
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 1.4px;
      fill: {t.muted};
    }}
    .badge-text {{
      font-size: 9px;
      font-weight: 700;
      letter-spacing: 1px;
      fill: {t.mint};
    }}
    .metric-val {{
      font-size: 19px;
      font-weight: 700;
      letter-spacing: -0.7px;
      fill: {t.ink};
    }}
    .metric-label {{
      font-size: 9.2px;
      font-weight: 500;
      letter-spacing: 0.7px;
      fill: {t.muted};
    }}
    .stack-k {{
      font-size: 9.2px;
      font-weight: 600;
      letter-spacing: 1.1px;
      fill: {t.muted};
    }}
    .stack-v {{
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 1.1px;
      fill: {t.sub};
    }}

    @keyframes dotBreathe {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.46; }}
    }}
    @keyframes haloPulse {{
      0% {{ opacity: 0.55; transform: scale(1); }}
      75%, 100% {{ opacity: 0; transform: scale(2.35); }}
    }}
    /* Complete on first paint (0..36%), softly resets, then calmly draws left-to-right */
    @keyframes curveCycle {{
      0%, 36% {{ stroke-dashoffset: 0; opacity: 1; }}
      43% {{ stroke-dashoffset: 0; opacity: 0; }}
      44% {{ stroke-dashoffset: {curve_len}; opacity: 0; }}
      46% {{ stroke-dashoffset: {curve_len}; opacity: 1; }}
      84%, 100% {{ stroke-dashoffset: 0; opacity: 1; }}
    }}
    @keyframes areaBreath {{
      0%, 100% {{ opacity: 0.92; }}
      50% {{ opacity: 0.65; }}
    }}
    @keyframes endBeacon {{
      0%, 100% {{ opacity: 0.55; transform: scale(1); }}
      50% {{ opacity: 0.14; transform: scale(2.1); }}
    }}
    @keyframes sheenMove {{
      0%, 68% {{ transform: translateX(-380px); }}
      100% {{ transform: translateX(420px); }}
    }}

    .dot-core {{ animation: dotBreathe 2.8s ease-in-out infinite; }}
    .dot-halo {{
      transform-box: fill-box;
      transform-origin: center;
      animation: haloPulse 2.8s ease-out infinite;
    }}
    .curve-line {{
      stroke-dasharray: {curve_len};
      stroke-dashoffset: 0;
      animation: curveCycle 8.6s cubic-bezier(0.22, 1, 0.36, 1) infinite;
    }}
    .curve-fill {{ animation: areaBreath 6.4s ease-in-out infinite; }}
    .end-halo {{
      transform-box: fill-box;
      transform-origin: center;
      animation: endBeacon 2.6s ease-in-out infinite;
    }}
    .sheen-band {{ animation: sheenMove 11.5s ease-in-out infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      * {{
        animation: none !important;
        stroke-dashoffset: 0 !important;
      }}
      .curve-line {{ opacity: 1 !important; }}
      .sheen-band {{ opacity: 0 !important; }}
    }}
  </style>

  <!-- Layer 1: 4-edge feathered drafting grid & studio lamp wash (seamless on #0d1117 / #ffffff) -->
  <g mask="url(#featherH)">
    <g mask="url(#featherV)">
      <rect width="900" height="260" fill="url(#lampWash)"/>
      <rect width="900" height="260" fill="url(#leftGlow)"/>
      <rect width="900" height="260" fill="url(#gridMajor)"/>
    </g>
  </g>

  <!-- Subtle drafting registration crosshairs -->
  {render_crosshair(24, 22, 3.5, t.crosshair)}
  {render_crosshair(520, 22, 3.5, t.crosshair)}

  <!-- Layer 2: Left Identity & Positioning -->
  <g id="hero-identity">
    <circle cx="30" cy="46" r="4.2" fill="none" stroke="{t.mint}" stroke-width="1.2" class="dot-halo"/>
    <circle cx="30" cy="46" r="3.4" fill="{t.mint}" class="dot-core"/>
    <text x="42" y="49.5" class="eyebrow">{escape(HERO_COPY["eyebrow"])}</text>

    <text x="24" y="101" class="name">{escape(HERO_COPY["name"])}</text>
    <text x="25" y="130" class="en-role">{escape(HERO_COPY["en_role"])}</text>
    <text x="25" y="159" class="cn-line">{escape(HERO_COPY["cn_line"])}</text>

    {pills_svg}
  </g>

  <!-- Quiet drafting tick scale under left column -->
  <g mask="url(#tickFade)">
    <line x1="24" y1="244" x2="508" y2="244" stroke="{t.ruler_minor}" stroke-width="1"/>
    <rect x="24" y="238" width="484" height="6" fill="url(#leftTicks)"/>
  </g>

  <!-- Layer 3: Right Liquid Glass "Desk Telemetry" Card -->
  <g id="desk-telemetry">
    <rect x="{card_x:.1f}" y="{card_y:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="{card_r:.1f}"
          fill="url(#cardGrad)" stroke="{t.card_border}" stroke-width="1" filter="url(#glassShadow)"/>
    <rect x="{card_x + 1:.1f}" y="{card_y + 1:.1f}" width="{card_w - 2:.1f}" height="{card_h - 2:.1f}" rx="{card_r - 1:.1f}"
          fill="none" stroke="{t.card_inner_stroke}" stroke-width="1"/>
    <line x1="{card_x + card_r:.1f}" y1="{card_y + 0.8:.1f}" x2="{card_x + card_w - card_r:.1f}" y2="{card_y + 0.8:.1f}"
          stroke="url(#cardRim)" stroke-width="1.2" stroke-linecap="round"/>

    <!-- Subtle periodic light sheen across glass -->
    <g clip-path="url(#cardClip)">
      <rect class="sheen-band" x="{card_x:.1f}" y="{card_y - 20:.1f}" width="110" height="{card_h + 40:.1f}"
            fill="url(#sheenGrad)" transform="skewX(-18)"/>
    </g>

    <!-- Card Header -->
    <text x="{inner_x:.1f}" y="44" class="card-kicker">{escape(HERO_COPY["telemetry_title"])}</text>
    <g transform="translate({card_x + card_w - pad_x - 49:.1f}, 31)">
      <rect x="0" y="0" width="49" height="17" rx="8.5" fill="{t.badge_bg}" stroke="{t.badge_border}" stroke-width="0.9"/>
      <circle cx="10.5" cy="8.5" r="2.3" fill="{t.mint}" class="dot-core"/>
      <text x="17.5" y="11.6" class="badge-text">{escape(HERO_COPY["telemetry_badge"])}</text>
    </g>

    <!-- Market curve plot -->
    {chart_grid_svg}
    <path d="{area_d}" fill="url(#curveArea)" class="curve-fill"/>
    <!-- Base architectural guide curve (always visible) + luminous drawing curve -->
    <path d="{curve_d}" fill="none" stroke="url(#curveStroke)" stroke-width="1.6"
          stroke-linecap="round" stroke-linejoin="round" opacity="0.30"/>
    <path d="{curve_d}" fill="none" stroke="url(#curveStroke)" stroke-width="2.1"
          stroke-linecap="round" stroke-linejoin="round" class="curve-line"/>
    {pivots_svg}
    <!-- Pulsing terminal beacon -->
    <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="5" fill="{t.mint}" opacity="0.28" class="end-halo"/>
    <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="3.3" fill="{t.mint}"/>
    <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="1.4" fill="{t.card_top}"/>

    <!-- Horizontal hairline 1 -->
    <line x1="{inner_x:.1f}" y1="{div1_y:.1f}" x2="{card_x + card_w - pad_x:.1f}" y2="{div1_y:.1f}"
          stroke="{t.divider}" stroke-width="1"/>

    <!-- Honest Telemetry Metrics (2 columns) -->
    <text x="{inner_x:.1f}" y="165" class="metric-val">{escape(HERO_COPY["metric_1_val"])}</text>
    <circle cx="{inner_x + 3.2:.1f}" cy="178.5" r="2.4" fill="{t.mint}"/>
    <text x="{inner_x + 10.5:.1f}" y="181.5" class="metric-label">{escape(HERO_COPY["metric_1_label"])}</text>

    <line x1="{mid_col_x:.1f}" y1="{div1_y + 10:.1f}" x2="{mid_col_x:.1f}" y2="{div2_y - 10:.1f}"
          stroke="{t.divider}" stroke-width="1"/>

    <text x="{mid_col_x + 16:.1f}" y="165" class="metric-val">{escape(HERO_COPY["metric_2_val"])}</text>
    <text x="{mid_col_x + 16:.1f}" y="181.5" class="metric-label">{escape(HERO_COPY["metric_2_label"])}</text>

    <!-- Horizontal hairline 2 -->
    <line x1="{inner_x:.1f}" y1="{div2_y:.1f}" x2="{card_x + card_w - pad_x:.1f}" y2="{div2_y:.1f}"
          stroke="{t.divider}" stroke-width="1"/>

    <!-- Bottom Stack Telemetry Bar -->
    <text x="{inner_x:.1f}" y="{stack_y:.1f}" class="stack-k">{escape(HERO_COPY["stack_label"])}</text>
    <g text-anchor="end">
      <text x="{card_x + card_w - pad_x:.1f}" y="{stack_y:.1f}" class="stack-v">
        <tspan fill="{stack_colors[0]}">●</tspan><tspan dx="4">{escape(stack_items[0])}</tspan><tspan dx="8" fill="{t.muted}">·</tspan><tspan dx="8" fill="{stack_colors[1]}">●</tspan><tspan dx="4">{escape(stack_items[1])}</tspan><tspan dx="8" fill="{t.muted}">·</tspan><tspan dx="8" fill="{stack_colors[2]}">●</tspan><tspan dx="4">{escape(stack_items[2])}</tspan>
      </text>
    </g>
  </g>
</svg>
'''


def render_market_engraving(t: Theme, x: float, y: float) -> str:
    """Delicate translucent candlestick & trend engraving balancing Tile 1's right side."""
    # 6 minimalist candlesticks (cx, wick_top, body_top, body_h, wick_bot, color_key)
    candles = [
        (0, 26, 30, 11, 45, "rose"),
        (16, 20, 25, 12, 41, "mint"),
        (32, 16, 22, 10, 36, "accent"),
        (48, 22, 26, 9, 39, "amber"),
        (64, 11, 16, 13, 33, "mint"),
        (80, 6, 11, 12, 26, "mint"),
    ]
    parts = [
        f'<g transform="translate({x:.1f}, {y:.1f})" opacity="{t.engrave_op:.2f}">',
        f'<line x1="-10" y1="44" x2="94" y2="44" stroke="{t.divider}" stroke-width="1"/>',
        f'<line x1="-10" y1="24" x2="94" y2="24" stroke="{t.divider}" stroke-width="1" stroke-dasharray="2 3"/>',
        f'<path d="M 0 36 C 20 30, 44 26, 64 20 S 74 15, 80 12" fill="none" stroke="{t.mint}" stroke-width="1.2" stroke-linecap="round" opacity="0.8"/>',
    ]
    for cx, wt, bt, bh, wb, ckey in candles:
        col = color_for(t, ckey)
        parts.append(
            f'<line x1="{cx}" y1="{wt}" x2="{cx}" y2="{wb}" stroke="{col}" stroke-width="1.1" stroke-linecap="round"/>'
        )
        parts.append(
            f'<rect x="{cx - 3.2:.1f}" y="{bt}" width="6.4" height="{bh}" rx="1.8" fill="{col}"/>'
        )
    parts.append("</g>")
    return "\n    ".join(parts)


def render_craft_tile(
    t: Theme,
    x: float,
    y: float,
    w: float,
    h: float,
    r: float,
    spec: dict,
    glow_id: str,
    icon_svg: str,
    extra_svg: str = "",
) -> str:
    pad_x = 18.0
    ix = x + pad_x
    accent_color = color_for(t, spec["accent_key"])

    chips_svg = []
    row_ys = [y + 44.5, y + 73.5]
    chip_h = 22.5
    for row_idx, row in enumerate(spec["rows"]):
        cx = ix
        ry = row_ys[row_idx]
        for label, ckey, cw in row:
            chips_svg.append(
                render_pill(
                    t=t,
                    x=cx,
                    y=ry,
                    w=cw,
                    h=chip_h,
                    label=label,
                    dot_color=color_for(t, ckey),
                    grad_id="chipGrad",
                    rim_id="chipRim",
                    font_size=11.0,
                )
            )
            cx += cw + 8.0

    chips_joined = "\n    ".join(chips_svg)
    return f'''  <g>
    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}"
          fill="url(#tileGrad)" stroke="{t.card_border}" stroke-width="1" filter="url(#tileShadow)"/>
    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="url(#{glow_id})"/>
    <rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{w - 2:.1f}" height="{h - 2:.1f}" rx="{r - 1:.1f}"
          fill="none" stroke="{t.card_inner_stroke}" stroke-width="1"/>
    <line x1="{x + r:.1f}" y1="{y + 0.8:.1f}" x2="{x + w - r:.1f}" y2="{y + 0.8:.1f}"
          stroke="url(#tileRim)" stroke-width="1.1" stroke-linecap="round"/>

    <!-- Header -->
    <g transform="translate({ix:.1f}, {y + 15.5:.1f})">
      {icon_svg}
    </g>
    <text x="{ix + 19:.1f}" y="{y + 26.5:.1f}" class="tile-title">{escape(spec["title"])}</text>
    <text x="{x + w - pad_x:.1f}" y="{y + 26:.1f}" text-anchor="end" class="tile-kicker">
      <tspan fill="{accent_color}">{escape(spec["index"])}</tspan><tspan dx="5">·</tspan><tspan dx="5" class="tile-kicker-cn">{escape(spec["cn_tag"])}</tspan>
    </text>
    <line x1="{ix:.1f}" y1="{y + 36:.1f}" x2="{x + w - pad_x:.1f}" y2="{y + 36:.1f}"
          stroke="{t.divider}" stroke-width="1"/>

    {extra_svg}

    <!-- Chips -->
    {chips_joined}
  </g>'''


def build_craft(t: Theme) -> str:
    # 50/50 split centered cleanly at x=450, matching Hero's 24px horizontal rail
    tile_y, tile_h, tile_r = 8.0, 104.0, 16.0
    left_x, tile_w = 24.0, 418.0
    right_x = 458.0

    market_icon = (
        f'<path d="M 1 11 L 4.5 7 L 7.2 8.8 L 11.5 3" fill="none" stroke="{t.mint}" '
        f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="11.5" cy="3" r="1.6" fill="{t.mint}" class="dot-soft"/>'
    )
    craft_icon = (
        f'<path d="M 4 3.2 L 1 6.5 L 4 9.8 M 8.5 3.2 L 11.5 6.5 L 8.5 9.8" fill="none" '
        f'stroke="{t.accent}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Subtle candlestick architectural engraving on right side of Tile 1
    market_engraving = render_market_engraving(t, left_x + tile_w - 114.0, tile_y + 47.0)

    left_tile = render_craft_tile(
        t, left_x, tile_y, tile_w, tile_h, tile_r,
        CRAFT_COPY["left"], "leftTileGlow", market_icon, extra_svg=market_engraving
    )
    right_tile = render_craft_tile(
        t, right_x, tile_y, tile_w, tile_h, tile_r,
        CRAFT_COPY["right"], "rightTileGlow", craft_icon
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 120" width="900" height="120" role="img" aria-label="Market Focus and Engineering Craft">
  <title>Market Focus &amp; Engineering Craft — @shangchaovo</title>
  <defs>
    <linearGradient id="tileGrad" x1="0%" y1="0%" x2="8%" y2="100%">
      <stop offset="0%" stop-color="{t.card_top}" stop-opacity="{t.card_op}"/>
      <stop offset="100%" stop-color="{t.card_bot}" stop-opacity="{t.card_op}"/>
    </linearGradient>
    <linearGradient id="tileRim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.card_rim}" stop-opacity="0"/>
      <stop offset="16%" stop-color="{t.card_rim}" stop-opacity="{t.card_rim_op}"/>
      <stop offset="84%" stop-color="{t.card_rim}" stop-opacity="{t.card_rim_op}"/>
      <stop offset="100%" stop-color="{t.card_rim}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="leftTileGlow" cx="12%" cy="10%" r="55%">
      <stop offset="0%" stop-color="{t.mint_glow}" stop-opacity="{t.mint_glow_op}"/>
      <stop offset="100%" stop-color="{t.mint_glow}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="rightTileGlow" cx="88%" cy="10%" r="55%">
      <stop offset="0%" stop-color="{t.accent_glow}" stop-opacity="{t.accent_glow_op}"/>
      <stop offset="100%" stop-color="{t.accent_glow}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="chipGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t.pill_top}"/>
      <stop offset="100%" stop-color="{t.pill_bot}"/>
    </linearGradient>
    <linearGradient id="chipRim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.pill_rim}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t.pill_rim}" stop-opacity="{t.pill_rim_op}"/>
      <stop offset="78%" stop-color="{t.pill_rim}" stop-opacity="{t.pill_rim_op}"/>
      <stop offset="100%" stop-color="{t.pill_rim}" stop-opacity="0"/>
    </linearGradient>
    <filter id="tileShadow" x="-6%" y="-14%" width="112%" height="144%">
      <feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="{t.card_shadow_color}" flood-opacity="{t.card_shadow_op * 0.82:.3f}"/>
    </filter>
  </defs>

  <style>
    .tile-title {{
      font-family: {FONT_SANS};
      font-size: 13px;
      font-weight: 600;
      letter-spacing: -0.1px;
      fill: {t.ink};
    }}
    .tile-kicker {{
      font-family: {FONT_MONO};
      font-size: 10px;
      font-weight: 500;
      letter-spacing: 0.7px;
      fill: {t.muted};
    }}
    .tile-kicker-cn {{
      font-family: {FONT_SANS};
      font-size: 10.2px;
      letter-spacing: 0.4px;
    }}
    .pill-text {{
      font-family: {FONT_SANS};
      font-size: 11px;
      font-weight: 500;
      fill: {t.sub};
    }}
    @keyframes softPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    .dot-soft {{ animation: softPulse 3.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
    }}
  </style>

{left_tile}
{right_tile}
</svg>
'''


def build_footer(t: Theme) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 40" width="900" height="40" role="img" aria-label="Studio Desk Footer — @shangchaovo">
  <title>Crafted on macOS &amp; Cloudflare Edge — @shangchaovo</title>
  <defs>
    <!-- Repeating architectural tick-ruler pattern (12px minor / 60px major) -->
    <pattern id="rulerTicks" x="24" y="8" width="60" height="8" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="0" y2="7" stroke="{t.ruler_major}" stroke-width="1"/>
      <line x1="12" y1="0" x2="12" y2="3.5" stroke="{t.ruler_minor}" stroke-width="1"/>
      <line x1="24" y1="0" x2="24" y2="3.5" stroke="{t.ruler_minor}" stroke-width="1"/>
      <line x1="36" y1="0" x2="36" y2="3.5" stroke="{t.ruler_minor}" stroke-width="1"/>
      <line x1="48" y1="0" x2="48" y2="3.5" stroke="{t.ruler_minor}" stroke-width="1"/>
    </pattern>
    <linearGradient id="rulerFadeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="12%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="88%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="rulerMask">
      <rect x="0" y="0" width="900" height="22" fill="url(#rulerFadeGrad)"/>
    </mask>
  </defs>

  <style>
    .signoff {{
      font-family: {FONT_MONO};
      font-size: 9.8px;
      font-weight: 500;
      letter-spacing: 1.4px;
      fill: {t.muted};
    }}
    @keyframes quietBreath {{
      0%, 100% {{ opacity: 0.95; }}
      50% {{ opacity: 0.40; }}
    }}
    .signoff-dot {{ animation: quietBreath 3.6s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
    }}
  </style>

  <!-- Architectural drafting tick-ruler -->
  <g mask="url(#rulerMask)">
    <line x1="24" y1="8" x2="876" y2="8" stroke="{t.ruler_minor}" stroke-width="1"/>
    <rect x="24" y="8" width="852" height="8" fill="url(#rulerTicks)"/>
  </g>

  <!-- Quiet studio sign-off (inline dot stays locked across all OS fonts) -->
  <g>
    {render_crosshair(28, 29.5, 2.8, t.crosshair)}
    {render_crosshair(872, 29.5, 2.8, t.crosshair)}
    <text x="450" y="32.5" text-anchor="middle" class="signoff">
      <tspan fill="{t.mint}" font-size="7.6" dy="-0.6" class="signoff-dot">●</tspan><tspan dx="8" dy="0.6">{escape(FOOTER_COPY["signoff"])}</tspan>
    </text>
  </g>
</svg>
'''


def validate_svg(path: Path, content: str) -> None:
    size = len(content.encode("utf-8"))
    if size >= 25_000:
        raise ValueError(f"{path.name} exceeds 25 KB limit ({size} bytes)")
    lower = content.lower()
    for forbidden in ("<foreignobject", "<script", "http://", "https://"):
        if forbidden == "http://":
            stripped = lower.replace('xmlns="http://www.w3.org/2000/svg"', "")
            if "http://" in stripped:
                raise ValueError(f"{path.name} contains forbidden external http:// reference")
        elif forbidden in lower:
            raise ValueError(f"{path.name} contains forbidden construct: {forbidden}")
    ET.fromstring(content)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "hero": build_hero,
        "craft": build_craft,
        "footer": build_footer,
    }
    for name, fn in builders.items():
        for theme_name, theme in THEMES.items():
            svg = fn(theme)
            out_path = ASSETS_DIR / f"{name}-{theme_name}.svg"
            validate_svg(out_path, svg)
            out_path.write_text(svg, encoding="utf-8")
            print(f"wrote {out_path.relative_to(ROOT)} ({len(svg.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()
