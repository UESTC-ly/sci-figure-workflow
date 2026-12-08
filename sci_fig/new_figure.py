#!/usr/bin/env python3
"""AI-first one-command figure script scaffolder (`python -m sci_fig.new_figure`).

Generates a pre-wired publication figure script (`quantitative` or `schematic`) with:
- Venue preset (`apply_preset`) & 21-theme switchable `PALETTE`
- Read-only SHA-256 data source binding (`load_json_dataset` / `load_csv_dataset`)
- 1.5 pt panel alignment assertion (`assert_panel_alignment`)
- Atomic `.svg` + `.pdf` + `600 DPI .png` + `.meta.json` export & caption linting
- Built-in `--qa` flag invoking `sci_fig.qa` immediately after render
"""

from __future__ import annotations

import argparse
from pathlib import Path

from .palette import list_themes
from .presets import PRESETS

QUANTITATIVE_SKELETON = '''#!/usr/bin/env python3
"""Publication quantitative figure: {fig_id}."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from sci_fig import (
    PALETTE,
    add_panel_label,
    apply_preset,
    assert_panel_alignment,
    create_figure,
    export_figure,
    get_focus_style,
    load_json_dataset,
    set_theme,
)
from sci_fig.qa import audit_figure_base

CAPTION = (
    "TODO: State panel meanings (a)-(b), physical units, sample/seed count n, "
    "and error-bar definition (mean ± SD or 95% Student-t CI) in direct academic prose."
)


def render(out_dir: Path, preset: str = "{preset}", theme: str = "{theme}") -> Path:
    set_theme(theme)
    apply_preset(preset)
    # TODO: Point to your frozen JSON/CSV result file (never hardcode experimental numbers)
    dataset = load_json_dataset(Path(__file__).resolve().parent / "results.json")

    fig = create_figure(preset, height_cm=7.2)
    gs = fig.add_gridspec(1, 2, left=0.08, right=0.97, bottom=0.18, top=0.88, wspace=0.34)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    xs = dataset.data["x"]
    ax_a.plot(xs, dataset.data["ours"], label="Ours", **get_focus_style(True))
    ax_a.plot(xs, dataset.data["baseline"], label="Baseline", **get_focus_style(False, 0))
    ax_a.set_xlabel("Operating Budget (unit)")
    ax_a.set_ylabel("Primary Metric (%)")
    ax_a.grid(axis="y", color=PALETTE["grid"], linewidth=0.55)
    ax_a.legend(loc="lower right")
    add_panel_label(ax_a, "a", preset=preset, x=-0.12, y=1.04)

    ax_b.scatter([1.0, 2.0], [92.5, 86.0], c=[PALETTE["navy"], PALETTE["gray_dark"]], s=36, zorder=4)
    ax_b.set_xlabel("Latency (ms)")
    ax_b.set_ylabel("Accuracy (%)")
    ax_b.grid(True, color=PALETTE["grid"], linewidth=0.55)
    add_panel_label(ax_b, "b", preset=preset, x=-0.12, y=1.04)

    align_report = assert_panel_alignment(fig, tolerance_pt=1.5)
    out_base = out_dir / "{fig_id}"
    export_figure(
        fig,
        out_base,
        preset=preset,
        figure_type="quantitative",
        generator_script=Path(__file__),
        sources=dataset.sources,
        alignment_report=align_report,
        caption=CAPTION,
    )
    plt.close(fig)
    return out_base


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", default="{preset}")
    parser.add_argument("--theme", default="{theme}", choices=({themes_tuple}))
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "out")
    parser.add_argument("--qa", action="store_true", help="Run automated QA gate immediately after export.")
    args = parser.parse_args()
    out_base = render(args.out_dir, preset=args.preset, theme=args.theme)
    print(f"Exported -> {{out_base}}.{{svg,pdf,png,meta.json}}")
    if args.qa:
        report = audit_figure_base(out_base, preset_override=args.preset)
        print(f"QA status: {{'PASS' if report.passed() else 'FAIL'}} (errors={{len(report.errors)}}, warns={{len(report.warnings)}})")
        for f in report.findings:
            print(f"  - [{{f.severity}}] ({{f.category}}) {{f.message}} {{('-> FIX: ' + f.fix_hint) if f.fix_hint else ''}}")
        return 0 if report.passed() else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

SCHEMATIC_SKELETON = '''#!/usr/bin/env python3
"""Publication vector/image-embedded architecture SVG: {fig_id}."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from sci_fig import PALETTE, export_svg_document, get_preset, primitives as P, set_theme
from sci_fig.qa import audit_figure_base

PT_PER_CM = 72.0 / 2.54

CAPTION = (
    "TODO: Describe the overall architecture flow, embedded real input/output thumbnails, "
    "spatial tensor scales, and operator symbols in direct academic prose."
)


def render(out_dir: Path, preset: str = "{preset}", theme: str = "{theme}") -> Path:
    set_theme(theme)
    spec = get_preset(preset)
    w_cm, h_cm = spec.width_cm, 6.4
    W, H = w_cm * PT_PER_CM, h_cm * PT_PER_CM

    # Replace with real dataset image crop via Image.open(...)
    sample_img = Image.new("RGB", (96, 96), (218, 224, 232))

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{{W:.2f}}pt" height="{{H:.2f}}pt" '
        f'viewBox="0 0 {{W:.2f}} {{H:.2f}}" style="background:#FFFFFF;font-family:{{P.FONT_SERIF}};">',
        *P.svg_defs_arrows(),
        *P.zone_backdrop(6.0, 6.0, W - 12.0, H - 12.0, title="(a) Architecture Overview"),
        *P.embedded_image_box(20.0, 38.0, 44.0, 44.0, sample_img),
        *P.op_block(86.0, 46.0, 62.0, 28.0, "Stage 1", sub_svg="H/4 × W/4", fill=P.PASTEL["mod_2d"]),
        *P.trapezoid_block(166.0, 46.0, 26.0, 28.0, 20.0, "↓2×", fill=P.PASTEL["op_warm"]),
        *P.op_block(210.0, 50.0, 68.0, 20.0, "Core Module", fill=P.PASTEL["mod_r3d"], stroke=PALETTE["navy"], stroke_w=1.1),
        P.ortho_arrow([(64.0, 60.0), (85.0, 60.0)]),
        P.ortho_arrow([(148.0, 60.0), (165.0, 60.0)]),
        P.ortho_arrow([(192.0, 60.0), (209.0, 60.0)]),
        "</svg>",
    ]

    out_base = out_dir / "{fig_id}"
    export_svg_document(
        "\\n".join(svg),
        out_base,
        preset=preset,
        width_cm=w_cm,
        height_cm=h_cm,
        generator_script=Path(__file__),
        figure_type="schematic",
        caption=CAPTION,
    )
    return out_base


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", default="{preset}")
    parser.add_argument("--theme", default="{theme}", choices=({themes_tuple}))
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "out")
    parser.add_argument("--qa", action="store_true")
    args = parser.parse_args()
    out_base = render(args.out_dir, preset=args.preset, theme=args.theme)
    if args.qa:
        report = audit_figure_base(out_base, preset_override=args.preset)
        return 0 if report.passed() else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True, dest="fig_id", help="Figure stem ID, e.g. fig2_architecture")
    parser.add_argument("--preset", default="ieee_double", choices=sorted(PRESETS), help="Target venue preset")
    parser.add_argument("--theme", default="nmi_steel", choices=list_themes(), help="Initial palette theme")
    parser.add_argument("--kind", default="quantitative", choices=("quantitative", "schematic"), help="Figure template type")
    parser.add_argument("--out", required=True, type=Path, help="Destination Python script path")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite if target exists")
    args = parser.parse_args(argv)

    if args.out.exists() and not args.overwrite:
        raise SystemExit(f"Target script already exists: {args.out} (pass --overwrite to replace)")

    themes_repr = ", ".join(repr(t) for t in list_themes())
    tpl = QUANTITATIVE_SKELETON if args.kind == "quantitative" else SCHEMATIC_SKELETON
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        tpl.format(fig_id=args.fig_id, preset=args.preset, theme=args.theme, themes_tuple=themes_repr),
        encoding="utf-8",
    )
    print(f"Scaffolded {args.kind} figure script: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
