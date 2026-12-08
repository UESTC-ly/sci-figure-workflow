"""Physical-size layout helpers and 1.5 pt panel alignment gate."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from .palette import PALETTE
from .presets import get_preset

CM_PER_INCH = 2.54
PT_PER_INCH = 72.0
DEFAULT_TOLERANCE_PT = 1.5


def cm_to_in(cm: float) -> float:
    return cm / CM_PER_INCH


def create_figure(
    preset: str = "ieee_double",
    height_cm: float | None = None,
    width_cm: float | None = None,
) -> Figure:
    """Create a Matplotlib Figure with exact physical dimensions in centimeters."""
    spec = get_preset(preset)
    w_cm = spec.width_cm if width_cm is None else width_cm
    h_cm = spec.default_height_cm if height_cm is None else height_cm
    return plt.figure(figsize=(cm_to_in(w_cm), cm_to_in(h_cm)), dpi=spec.png_dpi)


def add_panel_label(
    ax: Axes,
    letter: str,
    preset: str = "ieee_double",
    x: float = -0.02,
    y: float = 1.045,
) -> Any:
    """Place a standardized bold panel label (`a` or `(a)`) at a consistent axes-relative anchor."""
    spec = get_preset(preset)
    clean = letter.strip().strip("()")
    text = f"({clean})" if spec.panel_label_parens else clean
    return ax.text(
        x,
        y,
        text,
        transform=ax.transAxes,
        fontsize=spec.panel_label_pt,
        fontweight="bold",
        ha="left",
        va="bottom",
        color=PALETTE["ink"],
    )


def _axes_box_pt(fig: Figure, ax: Axes) -> dict[str, float]:
    w_pt = fig.get_figwidth() * PT_PER_INCH
    h_pt = fig.get_figheight() * PT_PER_INCH
    pos = ax.get_position()
    return {
        "x0": pos.x0 * w_pt,
        "y0": pos.y0 * h_pt,
        "x1": pos.x1 * w_pt,
        "y1": pos.y1 * h_pt,
        "width": pos.width * w_pt,
        "height": pos.height * h_pt,
    }


def _cluster_by_overlap(
    items: list[tuple[str, dict[str, float]]],
    lo_key: str,
    hi_key: str,
    min_overlap_ratio: float = 0.45,
) -> list[list[tuple[str, dict[str, float]]]]:
    groups: list[list[tuple[str, dict[str, float]]]] = []
    for item in items:
        _, box = item
        placed = False
        for group in groups:
            ref = group[0][1]
            inter = min(box[hi_key], ref[hi_key]) - max(box[lo_key], ref[lo_key])
            denom = max(min(box[hi_key] - box[lo_key], ref[hi_key] - ref[lo_key]), 1e-6)
            if inter / denom >= min_overlap_ratio:
                group.append(item)
                placed = True
                break
        if not placed:
            groups.append([item])
    return groups


def measure_panel_alignment(
    fig: Figure,
    *,
    tolerance_pt: float = DEFAULT_TOLERANCE_PT,
    gutter_tolerance_pt: float = DEFAULT_TOLERANCE_PT,
    exclude_axes: Iterable[Axes] = (),
    comparable_groups: Iterable[Iterable[Axes]] | None = None,
    exempt_equal_width: bool = False,
    exempt_equal_height: bool = False,
) -> dict[str, Any]:
    """Measure rendered plot-area rectangles and audit alignment within 1.5 pt."""
    fig.canvas.draw()
    excluded = set(exclude_axes)
    ax_to_panel: dict[Axes, tuple[str, dict[str, float]]] = {}
    panels: list[tuple[str, dict[str, float]]] = []
    for idx, ax in enumerate(fig.axes):
        if ax in excluded or not ax.get_visible():
            continue
        if getattr(ax, "_colorbar", None) is not None or ax.get_label() == "<colorbar>":
            continue
        entry = (f"panel_{idx}", _axes_box_pt(fig, ax))
        panels.append(entry)
        ax_to_panel[ax] = entry

    findings: list[dict[str, Any]] = []
    max_dev = 0.0

    def record(check: str, group_ids: list[str], spread: float, tol: float) -> None:
        nonlocal max_dev
        max_dev = max(max_dev, spread)
        if spread > tol:
            findings.append({
                "severity": "ERROR",
                "check": check,
                "panels": group_ids,
                "spread_pt": round(spread, 3),
                "tolerance_pt": tol,
            })

    def _audit_subset(subset: list[tuple[str, dict[str, float]]]) -> None:
        if len(subset) < 2:
            return
        rows = _cluster_by_overlap(subset, "y0", "y1")
        for row in rows:
            if len(row) < 2:
                continue
            row_sorted = sorted(row, key=lambda pair: pair[1]["x0"])
            ids = [pid for pid, _ in row_sorted]
            record("row_top_edge", ids, max(b["y1"] for _, b in row_sorted) - min(b["y1"] for _, b in row_sorted), tolerance_pt)
            record("row_bottom_edge", ids, max(b["y0"] for _, b in row_sorted) - min(b["y0"] for _, b in row_sorted), tolerance_pt)
            if not exempt_equal_height:
                record("row_height", ids, max(b["height"] for _, b in row_sorted) - min(b["height"] for _, b in row_sorted), tolerance_pt)
            if not exempt_equal_width:
                record("row_width", ids, max(b["width"] for _, b in row_sorted) - min(b["width"] for _, b in row_sorted), tolerance_pt)
            if len(row_sorted) >= 3:
                gutters = [row_sorted[i + 1][1]["x0"] - row_sorted[i][1]["x1"] for i in range(len(row_sorted) - 1)]
                record("row_gutter", ids, max(gutters) - min(gutters), gutter_tolerance_pt)

        cols = _cluster_by_overlap(subset, "x0", "x1")
        for col in cols:
            if len(col) < 2:
                continue
            col_sorted = sorted(col, key=lambda pair: pair[1]["y0"])
            ids = [pid for pid, _ in col_sorted]
            record("col_left_edge", ids, max(b["x0"] for _, b in col_sorted) - min(b["x0"] for _, b in col_sorted), tolerance_pt)
            record("col_right_edge", ids, max(b["x1"] for _, b in col_sorted) - min(b["x1"] for _, b in col_sorted), tolerance_pt)
            if not exempt_equal_width:
                record("col_width", ids, max(b["width"] for _, b in col_sorted) - min(b["width"] for _, b in col_sorted), tolerance_pt)
            if len(col_sorted) >= 3:
                gutters = [col_sorted[i + 1][1]["y0"] - col_sorted[i][1]["y1"] for i in range(len(col_sorted) - 1)]
                record("col_gutter", ids, max(gutters) - min(gutters), gutter_tolerance_pt)

    if comparable_groups is not None:
        for grp in comparable_groups:
            subset = [ax_to_panel[ax] for ax in grp if ax in ax_to_panel]
            _audit_subset(subset)
    else:
        _audit_subset(panels)

    status = "PASS" if not findings else "FAIL"
    return {
        "status": status,
        "panel_count": len(panels),
        "tolerance_pt": tolerance_pt,
        "gutter_tolerance_pt": gutter_tolerance_pt,
        "max_deviation_pt": round(max_dev, 3),
        "panels": {pid: {k: round(v, 3) for k, v in box.items()} for pid, box in panels},
        "findings": findings,
    }


def assert_panel_alignment(
    fig: Figure,
    *,
    tolerance_pt: float = DEFAULT_TOLERANCE_PT,
    gutter_tolerance_pt: float = DEFAULT_TOLERANCE_PT,
    exclude_axes: Iterable[Axes] = (),
    comparable_groups: Iterable[Iterable[Axes]] | None = None,
    exempt_equal_width: bool = False,
    exempt_equal_height: bool = False,
) -> dict[str, Any]:
    """Enforce the 1.5 pt panel alignment gate before exporting a multi-panel figure."""
    report = measure_panel_alignment(
        fig,
        tolerance_pt=tolerance_pt,
        gutter_tolerance_pt=gutter_tolerance_pt,
        exclude_axes=exclude_axes,
        comparable_groups=comparable_groups,
        exempt_equal_width=exempt_equal_width,
        exempt_equal_height=exempt_equal_height,
    )
    if report["status"] != "PASS":
        details = "; ".join(
            f"{f['check']}({f['panels']}): {f['spread_pt']}pt > {f['tolerance_pt']}pt"
            for f in report["findings"]
        )
        raise AssertionError(f"Panel alignment gate failed ({tolerance_pt} pt): {details}")
    return report
