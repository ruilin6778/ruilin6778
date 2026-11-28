#!/usr/bin/env python3
"""Rebuild the SVG assets used by this profile README.

    python3 assets/generate.py            # write header/footer/typing SVGs
    python3 assets/generate.py --preview  # also write static snapshots to .preview/
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
OUT = HERE
PREVIEW = HERE.parent / ".preview"

# JetBrains Mono / Fira Code / Noto / Sarasa first, CJK-capable mono fallbacks last.
FONT = ("'JetBrains Mono','Fira Code','Noto Sans Mono CJK SC','Sarasa Mono SC',"
        "'Cascadia Mono',Consolas,'Noto Sans CJK SC',monospace")

HEADER_SUB = {
    "en": "Rust \u00b7 TypeScript \u00b7 Python",
    "zh": "\u5199 Web \u5e94\u7528\uff0c\u4e5f\u5199\u81ea\u5df1\u7684\u5de5\u5177",
}
FOOTER_TEXT = {
    "en": "thanks for stopping by",
    "zh": "\u8c22\u8c22\u8def\u8fc7\uff0c\u6b22\u8fce\u6765\u4fe1",
}
TYPING_LINES = {
    "en": [
        "Building web apps with Rust, TypeScript and Python",
        "Writing my own tools",
        "Fast, small, readable",
    ],
    "zh": [
        "\u5199 Web \u5e94\u7528\uff0c\u4e5f\u5199\u81ea\u5df1\u7684\u5de5\u5177",
        "\u5feb\u3001\u5c0f\u3001\u80fd\u4e00\u53e3\u6c14\u8bfb\u5b8c",
        "Rust / TypeScript / Python",
    ],
}


def header_svg(sub: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 220" width="1200" height="220" role="img" aria-label="Ruilin — {escape(sub)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#1E3A8A"/>
      <stop offset="0.5" stop-color="#4C1D95"/>
      <stop offset="1" stop-color="#0F172A"/>
    </linearGradient>
    <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.12"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0.03"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="220" fill="url(#bg)"/>
  <path d="M0,164 C180,204 340,116 520,142 C700,170 860,212 1030,186 C1110,173 1160,158 1200,150 L1200,220 L0,220 Z" fill="url(#wave)"/>
  <path d="M0,182 C200,220 360,138 540,162 C720,188 880,224 1060,198 C1120,189 1165,177 1200,171" fill="none" stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="2"/>
  <text x="600" y="106" text-anchor="middle" font-family="{FONT}" font-size="62" font-weight="700" letter-spacing="8" fill="#F8FAFC">Ruilin</text>
  <text x="600" y="142" text-anchor="middle" font-family="{FONT}" font-size="17" letter-spacing="3" fill="#C7D2FE" fill-opacity="0.88">{escape(sub)}</text>
</svg>
'''


def footer_svg(text: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 150" width="1200" height="150" role="img" aria-label="{escape(text)}">
  <defs>
    <linearGradient id="fbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#0F172A"/>
      <stop offset="0.5" stop-color="#4C1D95"/>
      <stop offset="1" stop-color="#1E3A8A"/>
    </linearGradient>
  </defs>
  <path d="M0,44 C160,14 320,74 480,58 C660,40 820,8 1000,34 C1080,46 1140,58 1200,50 L1200,150 L0,150 Z" fill="url(#fbg)"/>
  <path d="M0,44 C160,14 320,74 480,58 C660,40 820,8 1000,34 C1080,46 1140,58 1200,50" fill="none" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="2"/>
  <text x="600" y="114" text-anchor="middle" font-family="{FONT}" font-size="15" letter-spacing="4" fill="#E2E8F0" fill-opacity="0.72">{escape(text)}</text>
</svg>
'''


def typing_svg(lines, animate: bool = True) -> str:
    """One line at a time, characters revealed left to right, gradient + glow."""
    per, fin, hold, fout, gap, pad = 0.020, 0.06, 1.30, 0.28, 0.18, 0.45
    plan, t = [], pad
    for text in lines:
        type_dur = len(text) * per
        plan.append((text, t, type_dur))
        t += type_dur + hold + fout + gap
    total = t

    parts = []
    for idx, (text, start, type_dur) in enumerate(plan):
        out_at = start + type_dur + hold
        # Static fallback: only the first line is visible if SMIL never runs.
        idle = "1" if idx == 0 else "0"
        spans = []
        for j, ch in enumerate(text):
            if not animate:
                spans.append(f"<tspan>{escape(ch)}</tspan>")
                continue
            t_in = start + j * per
            kts = ";".join(
                f"{min(max(k, 0.0), 1.0):.4f}"
                for k in (0.0, t_in / total, (t_in + fin) / total,
                          out_at / total, (out_at + fout) / total, 1.0)
            )
            spans.append(
                f'<tspan opacity="{idle}"><animate attributeName="opacity" '
                f'values="0;0;1;1;0;0" keyTimes="{kts}" '
                f'dur="{total:.2f}s" repeatCount="indefinite"/>'
                f"{escape(ch)}</tspan>"
            )
        parts.append(
            '  <text x="410" y="44" text-anchor="middle" font-family="' + FONT + '" '
            'font-size="24" font-weight="700" letter-spacing="1" xml:space="preserve">'
            + "".join(spans) + "</text>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 66" width="820" height="66" role="img" aria-label="{escape(lines[0])}">
  <defs>
    <linearGradient id="ink" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#3B82F6"/>
      <stop offset="0.45" stop-color="#8B5CF6"/>
      <stop offset="1" stop-color="#EC4899"/>
    </linearGradient>
    <filter id="glow" x="-25%" y="-60%" width="150%" height="220%">
      <feGaussianBlur stdDeviation="3.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  <g filter="url(#glow)" fill="url(#ink)">
{chr(10).join(parts)}
  </g>
</svg>
'''


def main() -> None:
    want_preview = "--preview" in sys.argv
    for lang in ("en", "zh"):
        (OUT / f"header-{lang}.svg").write_text(header_svg(HEADER_SUB[lang]), encoding="utf-8")
        (OUT / f"footer-{lang}.svg").write_text(footer_svg(FOOTER_TEXT[lang]), encoding="utf-8")
        (OUT / f"typing-{lang}.svg").write_text(typing_svg(TYPING_LINES[lang]), encoding="utf-8")
        if want_preview:
            PREVIEW.mkdir(exist_ok=True)
            (PREVIEW / f"typing-{lang}.svg").write_text(typing_svg(TYPING_LINES[lang], False), encoding="utf-8")
    print("assets:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))


if __name__ == "__main__":
    main()
