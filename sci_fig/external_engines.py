"""External professional rendering engine bridge & hybrid panel compositor.

Supports two workflows:
1. Direct headless CLI invocation when locally installed:
   - MATLAB (`matlab -batch ...`) / GNU Octave (`octave --no-gui ...`)
   - Blender (`blender -b -P ...`) for 3D optical/mechanical/PBR physical renders
   - ParaView (`pvpython ...`) / CloudCompare (`CloudCompare -SILENT ...`)
   - Python VTK/3D engines (`pyvista`, `open3d`)
2. Hybrid handoff when software runs in a VM / remote workstation:
   - Export clean white-background 600 DPI bare renders (no UI chrome, no text)
   - Feed into `compose_external_panels()` for unified physical width, panel labels,
     1.5 pt alignment, `.meta.json` provenance, and `sci_fig.qa`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from PIL import Image

from .data_binding import SourceRef
from .export import export_figure
from .layout import add_panel_label, assert_panel_alignment, create_figure
from .palette import PALETTE
from .presets import apply_preset


@dataclass(frozen=True)
class EngineInfo:
    name: str
    kind: str  # "cli" | "python"
    available: bool
    path: str | None
    best_for: str
    headless_cmd: str


def _find_cli(candidates: tuple[str, ...], app_globs: tuple[str, ...] = ()) -> str | None:
    for cmd in candidates:
        hit = shutil.which(cmd)
        if hit:
            return hit
    for pattern in app_globs:
        matches = sorted(Path("/Applications").glob(pattern))
        for m in matches:
            if m.is_file():
                return str(m)
    return None


def detect_engines() -> dict[str, EngineInfo]:
    """Detect locally callable professional scientific/3D plotting engines."""
    specs = [
        ("matlab", "cli", ("matlab",), ("MATLAB_*.app/bin/matlab",), "Signal processing, wavelets, 3D surfaces, vector PDF via exportgraphics", "matlab -batch \"run('<script.m>')\""),
        ("octave", "cli", ("octave", "octave-cli"), (), "Open-source MATLAB-compatible numerical & surface plotting", "octave --no-gui <script.m>"),
        ("blender", "cli", ("blender",), ("Blender.app/Contents/MacOS/Blender",), "3D optical/mechanical/robotics & PBR physical schematics", "blender -b -P <render_scene.py>"),
        ("paraview", "cli", ("pvpython",), ("ParaView-*.app/Contents/bin/pvpython",), "Large-scale 3D point clouds & physical field rendering (VTK)", "pvpython <render_cloud.py>"),
        ("cloudcompare", "cli", ("CloudCompare", "cloudcompare"), ("CloudCompare.app/Contents/MacOS/CloudCompare",), "Raw LiDAR / 3D point cloud inspection & rendering", "CloudCompare -SILENT -O <cloud.ply> ..."),
        ("inkscape", "cli", ("inkscape",), ("Inkscape.app/Contents/MacOS/inkscape",), "Vector SVG post-editing & lossless SVG->PDF/EPS conversion", "inkscape <in.svg> --export-filename=<out.pdf>"),
        ("pyvista", "python", (), (), "Headless VTK 3D point clouds, fitted surfaces & height maps in Python", "uv pip install pyvista  # off_screen=True"),
        ("open3d", "python", (), (), "Headless 3D point cloud / mesh rendering in Python", "uv pip install open3d"),
    ]

    found: dict[str, EngineInfo] = {}
    for name, kind, cmds, globs, best_for, cmd_hint in specs:
        if kind == "cli":
            exe = _find_cli(cmds, globs)
            found[name] = EngineInfo(name, kind, exe is not None, exe, best_for, cmd_hint)
        else:
            spec = importlib.util.find_spec(name)
            loc = spec.origin if spec else None
            found[name] = EngineInfo(name, kind, spec is not None, loc, best_for, cmd_hint)
    return found


def run_matlab_batch(script_path: Path, *, cwd: Path | None = None, timeout_s: int = 180) -> subprocess.CompletedProcess[str]:
    """Execute a MATLAB .m plotting script headlessly via `matlab -batch`."""
    info = detect_engines()["matlab"]
    if not info.available or not info.path:
        raise RuntimeError(
            "MATLAB CLI not found on this machine. Install MATLAB (or GNU Octave), "
            "or run the generated .m script on a workstation and pass exported 600 DPI bare PNGs to compose_external_panels()."
        )
    stmt = f"addpath('{script_path.parent.resolve()}'); run('{script_path.resolve()}');"
    return subprocess.run(
        [info.path, "-batch", stmt],
        cwd=cwd or script_path.parent,
        check=True,
        capture_output=True,
        text=True,
        timeout=timeout_s,
    )


def run_blender_headless(script_path: Path, *, blend_file: Path | None = None, timeout_s: int = 300) -> subprocess.CompletedProcess[str]:
    """Execute a Blender Python rendering script headlessly via `blender -b -P`."""
    info = detect_engines()["blender"]
    if not info.available or not info.path:
        raise RuntimeError("Blender CLI not found. Install Blender to enable headless 3D optical/mechanical rendering.")
    cmd = [info.path, "-b"]
    if blend_file:
        cmd.append(str(blend_file))
    cmd.extend(["-P", str(script_path.resolve())])
    return subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=timeout_s)


def compose_external_panels(
    panels: list[dict[str, Any]],
    out_base: str | Path,
    *,
    preset: str = "ieee_double",
    height_cm: float | None = None,
    generator_script: str | Path,
    caption: str | None = None,
    sources: list[SourceRef | str | Path] = (),
) -> dict[str, Path]:
    """Composite clean bare renders from external software (MATLAB/Open3D/CloudCompare/Blender)
    into a unified publication figure with consistent typography, 1.5 pt alignment, and QA metadata.
    """
    spec = apply_preset(preset)
    n = len(panels)
    if n < 1:
        raise ValueError("compose_external_panels requires at least 1 panel.")

    h_cm = height_cm if height_cm is not None else max(4.8, spec.width_cm / max(n, 2) * 0.92)
    fig = create_figure(preset, height_cm=h_cm)
    gs = fig.add_gridspec(1, n, left=0.03, right=0.985, top=0.88, bottom=0.12, wspace=0.08)

    source_list: list[SourceRef | str | Path] = list(sources)
    for idx, item in enumerate(panels):
        img_path = Path(item["image"])
        if not img_path.is_file():
            raise FileNotFoundError(f"External render missing: {img_path}")
        source_list.append(img_path)

        ax = fig.add_subplot(gs[0, idx])
        with Image.open(img_path) as im:
            ax.imshow(im.convert("RGB"), aspect="auto")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_linewidth(0.70)
            sp.set_edgecolor(PALETTE["ink"])

        if item.get("xlabel"):
            ax.set_xlabel(str(item["xlabel"]), fontsize=spec.tick_font_pt, labelpad=3.0)
        letter = item.get("letter") or chr(ord("a") + idx)
        add_panel_label(ax, letter, preset=preset, x=0.0, y=1.04)

    align_report = assert_panel_alignment(fig, tolerance_pt=1.5) if n >= 2 else {"status": "SKIPPED_SINGLE_PANEL"}
    outputs = export_figure(
        fig,
        out_base,
        preset=preset,
        figure_type="qualitative",
        generator_script=generator_script,
        sources=source_list,
        statistics={"external_panel_count": n, "mode": "hybrid_external_compositor"},
        alignment_report=align_report,
        export_svg=False,
        export_pdf=True,
        export_png=True,
        caption=caption,
    )
    plt.close(fig)
    return outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect locally available external rendering engines.")
    parser.add_argument("--check", action="store_true", help="Print detected local engines.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    engines = detect_engines()
    if args.json:
        print(json.dumps({k: vars(v) for k, v in engines.items()}, indent=2, ensure_ascii=False))
    else:
        print("External Professional Engine Availability:")
        for info in engines.values():
            status = "AVAILABLE" if info.available else "NOT INSTALLED"
            loc = f" ({info.path})" if info.path else ""
            print(f"  - {info.name:13s} [{status:13s}]{loc}")
            print(f"      Best for: {info.best_for}")
            if not info.available:
                print(f"      Invoke/Install: {info.headless_cmd}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
