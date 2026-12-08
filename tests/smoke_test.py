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
    list_themes,
    set_theme,
)
from sci_fig.qa import QAReport, audit_figure_base, check_caption_text  # noqa: E402
import tpl_01_factorial_and_forest as tpl01  # noqa: E402
import tpl_02_neural_arch_svg as tpl02  # noqa: E402
import tpl_03_pareto_and_trajectory as tpl03  # noqa: E402


def main() -> int:
    # 1. Verify all 21 registered themes switch cleanly
    themes = list_themes()
    assert len(themes) == 21, f"Expected 21 themes, got {len(themes)}"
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

    # 4. Render & QA-audit all 3 templates across cool, warm_bio (nordic_ink), and vivid (npg_classic)
    with tempfile.TemporaryDirectory(prefix="sci_fig_smoke_") as td:
        out_dir = Path(td)
        for mod, theme in (
            (tpl01, "nordic_ink"),
            (tpl02, "nordic_ink"),
            (tpl03, "npg_classic"),
        ):
            base = mod.render(out_dir, preset="ieee_double", theme=theme)
            rep = audit_figure_base(base, preset_override="ieee_double")
            assert rep.passed(strict=True), f"{base.name} [{theme}] failed strict QA: {rep.to_dict()}"
            if mod is tpl02:
                assert rep.metrics.get("svg_embedded_images", 0) >= 6, "Expected embedded image & patch tokens in SVG!"

    set_theme("nmi_steel")
    print("All sci-figure-workflow end-to-end smoke tests PASSED (21 themes, 3 templates, SVG image embedding & QA gate).")
    return 0


def test_end_to_end_smoke() -> None:
    """Pytest entry point executing the full 21-theme + 3-template + QA smoke suite."""
    assert main() == 0


if __name__ == "__main__":
    raise SystemExit(main())
