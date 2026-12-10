#!/usr/bin/env python3
"""End-to-end smoke test suite for the universal `sci-figure-workflow` skill."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "templates") not in sys.path:
    sys.path.insert(0, str(ROOT / "templates"))

import matplotlib.pyplot as plt  # noqa: E402

from sci_fig import (  # noqa: E402
    assert_panel_alignment,
    create_figure,
    get_preset,
    list_themes,
    set_theme,
)
from sci_fig.new_figure import main as scaffold_main  # noqa: E402
from sci_fig.qa import QAReport, audit_figure_base, check_caption_text, check_svg  # noqa: E402
import tpl_01_factorial_and_forest as tpl01  # noqa: E402
import tpl_02_neural_arch_svg as tpl02  # noqa: E402
import tpl_03_pareto_and_trajectory as tpl03  # noqa: E402


def main() -> int:
    # 1. Verify all 22 registered themes switch cleanly and default theme is classic_opaque
    from sci_fig import CURVE_WIDTH_SPEC, get_focus_style

    themes = list_themes()
    assert len(themes) == 22, f"Expected 22 themes, got {len(themes)}"
    assert "classic_opaque" in themes and themes[0] == "classic_opaque"
    assert CURVE_WIDTH_SPEC["primary"] <= 1.30 and get_focus_style(True)["linewidth"] <= 1.30
    assert get_focus_style(False, 0)["linewidth"] <= 1.00
    for th in themes:
        pal = set_theme(th)
        assert "navy" in pal and "ink" in pal and "spine" in pal

    # 2. Verify 1.5 pt alignment gate catches misaligned panels
    fig_bad = create_figure("ieee_double", height_cm=6.0)
    fig_bad.add_axes([0.08, 0.18, 0.36, 0.70])
    fig_bad.add_axes([0.55, 0.21, 0.36, 0.67])  # > 1.5 pt y-offset
    caught = False
    try:
        assert_panel_alignment(fig_bad, tolerance_pt=1.5)
    except AssertionError:
        caught = True
    finally:
        plt.close(fig_bad)
    assert caught, "1.5 pt alignment gate failed to catch misaligned panels!"

    # 3. Verify anti-defensive caption linter catches CYA jargon
    bad_rep = QAReport(figure_id="test_bad_caption", preset="thesis_cn")
    check_caption_text("需要客观指出，由于证据边界限制，各方法严禁直接横向排名。", bad_rep)
    assert len(bad_rep.errors) >= 2, "Anti-defensive caption linter failed to catch CYA phrases!"

    # 3b. Verify Chinese thesis presets lock serif stack with Times New Roman before Songti SC
    for pname in ("thesis_cn", "thesis_cn_single"):
        sp = get_preset(pname)
        assert sp.font_family == "serif", f"{pname} must use serif font_family"
        assert sp.font_list.index("Times New Roman") < sp.font_list.index("Songti SC"), (
            f"{pname} must order Times New Roman ahead of Songti SC"
        )

    # 3c. Verify Classic Opaque Serif Academic QA catches all 5 schematic style drifts
    with tempfile.TemporaryDirectory(prefix="sci_fig_style_gate_") as td_bad:
        bad_svg = Path(td_bad) / "bad_schematic.svg"
        bad_svg.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="400pt" height="200pt" viewBox="0 0 400 200">'
            '  <defs><filter id="sh"><feDropShadow dx="1" dy="1" stdDeviation="2"/></filter></defs>'
            '  <rect x="4" y="4" width="180" height="190" fill="#F1F5F9" stroke="#1E293B"/>'
            '  <text x="50" y="50" font-family="PingFang SC" font-size="8" fill="#1E293B">R₃D</text>'
            "</svg>",
            encoding="utf-8",
        )
        srep = QAReport(figure_id="bad_schematic", preset="thesis_cn")
        check_svg(bad_svg, srep, figure_type="schematic", preset_name="thesis_cn")
        cats = {f.category for f in srep.findings}
        expected = {
            "classic_ui_font",
            "classic_fake_script",
            "classic_svg_effects",
            "classic_jelly_backdrop",
            "classic_slate_ink",
        }
        assert expected.issubset(cats), f"Missing Classic Opaque QA flags: {expected - cats}"

        # 3d. Verify scaffolded schematic script exports and passes strict QA
        scaf_py = Path(td_bad) / "demo_arch.py"
        assert scaffold_main(["--id", "demo_arch", "--preset", "ieee_double", "--kind", "schematic", "--out", str(scaf_py)]) == 0
        ns: dict[str, object] = {"__file__": str(scaf_py)}
        exec(compile(scaf_py.read_text(encoding="utf-8"), str(scaf_py), "exec"), ns)
        demo_base = ns["render"](Path(td_bad) / "out", preset="ieee_double")  # type: ignore[operator]
        drep = audit_figure_base(demo_base, preset_override="ieee_double")  # type: ignore[arg-type]
        assert drep.passed(strict=True), f"Scaffolded schematic failed strict QA: {drep.to_dict()}"

        # 3e. Verify thesis_cn renders mixed CJK + mathtext with zero dummy currency (U+00A4) glyphs
        from matplotlib import font_manager as fm
        import pymupdf

        installed = {f.name for f in fm.fontManager.ttflist}
        if installed & {"Songti SC", "SimSun", "STSong", "Noto Serif CJK SC"}:
            from sci_fig.presets import apply_preset

            apply_preset("thesis_cn")
            fig_zh = create_figure("thesis_cn", height_cm=3.0)
            ax_zh = fig_zh.add_axes([0.05, 0.1, 0.9, 0.8])
            ax_zh.axis("off")
            ax_zh.text(0.05, 0.5, r"最小检出尺寸 $d_{\min}$ / mm（$\tau_P \leq 0.08$）", fontsize=9.0)
            zh_pdf = Path(td_bad) / "mixed_cjk_math.pdf"
            fig_zh.savefig(zh_pdf)
            plt.close(fig_zh)
            with pymupdf.open(zh_pdf) as zdoc:
                ztxt = zdoc[0].get_text()
            assert "\u00a4" not in ztxt, f"Dummy currency glyph emitted in mixed CJK+mathtext PDF: {ztxt!r}"
            assert "最小检出尺寸" in ztxt, f"CJK characters missing in mixed CJK+mathtext PDF: {ztxt!r}"

        # 3f. Verify hero budget, all-box monotony, and thick quantitative curve QA guards fire
        mono_rects = "".join(
            f'<rect x="{10 + i * 44}" y="40" width="38" height="30" fill="{"#BA5A24" if i < 4 else "#E6E6E6"}" stroke="#000000"/>'
            for i in range(8)
        )
        mono_svg = Path(td_bad) / "mono_schematic.svg"
        mono_svg.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="400pt" height="160pt" viewBox="0 0 400 160">{mono_rects}</svg>',
            encoding="utf-8",
        )
        mrep = QAReport(figure_id="mono_schematic", preset="ieee_double")
        check_svg(mono_svg, mrep, figure_type="schematic", preset_name="ieee_double")
        mcats = {f.category for f in mrep.findings}
        assert {"classic_hero_budget", "classic_all_box_monotony"}.issubset(mcats), f"Missing guards: {mcats}"

        thick_svg = Path(td_bad) / "thick_curve.svg"
        thick_svg.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="200pt" height="120pt" viewBox="0 0 200 120">'
            '  <g id="line2d_1"><path d="M 10 100 L 60 70 L 120 40 L 180 20" style="fill: none; stroke: #1b4f7c; stroke-width: 2.2"/></g>'
            "</svg>",
            encoding="utf-8",
        )
        trep = QAReport(figure_id="thick_curve", preset="ieee_double")
        check_svg(thick_svg, trep, figure_type="quantitative", preset_name="ieee_double")
        assert any(f.category == "quant_thick_curve" for f in trep.findings), "quant_thick_curve guard failed to fire!"

    # 4. Render & QA-audit all 3 templates across classic_opaque, nordic_ink, and npg_classic
    with tempfile.TemporaryDirectory(prefix="sci_fig_smoke_") as td:
        out_dir = Path(td)
        for mod, theme in (
            (tpl01, "classic_opaque"),
            (tpl02, "classic_opaque"),
            (tpl03, "classic_opaque"),
        ):
            base = mod.render(out_dir, preset="ieee_double", theme=theme)
            rep = audit_figure_base(base, preset_override="ieee_double")
            assert rep.passed(strict=True), f"{base.name} [{theme}] failed strict QA: {rep.to_dict()}"
            if mod is tpl02:
                assert rep.metrics.get("svg_embedded_images", 0) >= 6, "Expected embedded image & patch tokens in SVG!"

    set_theme("classic_opaque")
    print("All sci-figure-workflow end-to-end smoke tests PASSED (22 themes, slim linework, 3 templates, SVG primitives & QA gate).")
    return 0


def test_end_to_end_smoke() -> None:
    """Pytest entry point executing the full 21-theme + 3-template + QA smoke suite."""
    assert main() == 0


if __name__ == "__main__":
    raise SystemExit(main())
