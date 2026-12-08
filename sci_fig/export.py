"""Atomic multi-format figure export (SVG + PDF + 600-DPI PNG + .meta.json provenance)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from matplotlib.figure import Figure

from .data_binding import SourceRef, file_sha256, find_project_root
from .palette import get_theme_name
from .presets import get_preset

CM_PER_INCH = 2.54


def _git_short_sha(repo: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "--no-optional-locks", "rev-parse", "--short", "HEAD"],
            cwd=repo,
            stderr=subprocess.DEVNULL,
        )
        return out.decode("utf-8").strip()
    except Exception:
        return "untracked"


def _atomic_write_bytes(target: Path, payload: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(payload)
        os.replace(tmp_path, target)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


def _atomic_write_text(target: Path, content: str) -> None:
    _atomic_write_bytes(target, content.encode("utf-8"))


def _normalize_sources(sources: Sequence[SourceRef | str | Path], repo: Path) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for item in sources:
        if isinstance(item, SourceRef):
            out.append({"path": item.rel_path, "sha256": item.sha256})
        else:
            p = Path(item)
            abs_p = p if p.is_absolute() else (repo / p)
            if abs_p.exists():
                try:
                    rel = abs_p.resolve().relative_to(repo.resolve()).as_posix()
                except ValueError:
                    rel = abs_p.resolve().as_posix()
            else:
                rel = p.as_posix()
            digest = file_sha256(abs_p) if abs_p.is_file() else "missing"
            out.append({"path": rel, "sha256": digest})
    return out


def export_figure(
    fig: Figure,
    out_base: str | Path,
    *,
    preset: str,
    figure_type: str = "quantitative",
    generator_script: str | Path,
    sources: Sequence[SourceRef | str | Path] = (),
    statistics: dict[str, Any] | None = None,
    alignment_report: dict[str, Any] | None = None,
    export_svg: bool = True,
    export_pdf: bool = True,
    export_png: bool = True,
    png_dpi: int | None = None,
    caption: str | None = None,
    project_root: Path | None = None,
    extra_meta: dict[str, Any] | None = None,
) -> dict[str, Path]:
    """Atomically export editable SVG, vector PDF, high-DPI PNG, and .meta.json provenance."""
    gen_path = Path(generator_script).resolve()
    base = Path(out_base)
    base.parent.mkdir(parents=True, exist_ok=True)
    repo = (project_root or find_project_root(gen_path)).resolve()
    spec = get_preset(preset)
    dpi = spec.png_dpi if png_dpi is None else png_dpi

    outputs: dict[str, Path] = {}
    outputs_rel: dict[str, str] = {}

    if export_svg:
        svg_path = base.with_suffix(".svg")
        fd, tmp_name = tempfile.mkstemp(prefix=".fig_", suffix=".svg", dir=base.parent)
        os.close(fd)
        tmp_path = Path(tmp_name)
        try:
            fig.savefig(tmp_path, format="svg", metadata={"Date": None})
            lines = tmp_path.read_text(encoding="utf-8").splitlines()
            cleaned = "\n".join(line.rstrip() for line in lines) + "\n"
            _atomic_write_text(svg_path, cleaned)
        finally:
            if tmp_path.exists():
                tmp_path.unlink()
        outputs["svg"] = svg_path
        outputs_rel["svg"] = svg_path.name

    if export_pdf:
        pdf_path = base.with_suffix(".pdf")
        fd, tmp_name = tempfile.mkstemp(prefix=".fig_", suffix=".pdf", dir=base.parent)
        os.close(fd)
        tmp_path = Path(tmp_name)
        try:
            fig.savefig(tmp_path, format="pdf", metadata={"CreationDate": None})
            os.replace(tmp_path, pdf_path)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink()
            raise
        outputs["pdf"] = pdf_path
        outputs_rel["pdf"] = pdf_path.name

    if export_png:
        png_path = base.with_suffix(".png")
        fd, tmp_name = tempfile.mkstemp(prefix=".fig_", suffix=".png", dir=base.parent)
        os.close(fd)
        tmp_path = Path(tmp_name)
        try:
            fig.savefig(tmp_path, format="png", dpi=dpi)
            os.replace(tmp_path, png_path)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink()
            raise
        outputs["png"] = png_path
        outputs_rel["png"] = png_path.name

    try:
        gen_rel = gen_path.relative_to(repo).as_posix()
    except ValueError:
        gen_rel = gen_path.name

    meta: dict[str, Any] = {
        "schema_version": "1.0",
        "figure_id": base.name,
        "figure_type": figure_type,
        "preset": preset,
        "theme": get_theme_name(),
        "width_cm": round(fig.get_figwidth() * CM_PER_INCH, 3),
        "height_cm": round(fig.get_figheight() * CM_PER_INCH, 3),
        "dpi": dpi,
        "git_commit": _git_short_sha(repo),
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generator_script": gen_rel,
        "sources": _normalize_sources(sources, repo),
        "statistics": statistics or {},
        "outputs": outputs_rel,
        "panel_alignment": alignment_report or {"status": "SKIPPED_SINGLE_PANEL"},
    }
    if caption is not None:
        meta["caption"] = caption.strip()
    if extra_meta:
        meta["extra"] = extra_meta

    meta_path = Path(f"{base}.meta.json")
    _atomic_write_text(meta_path, json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    outputs["meta"] = meta_path
    return outputs


def export_svg_document(
    svg_text: str,
    out_base: str | Path,
    *,
    preset: str,
    width_cm: float,
    height_cm: float,
    generator_script: str | Path,
    sources: Sequence[SourceRef | str | Path] = (),
    statistics: dict[str, Any] | None = None,
    figure_type: str = "schematic",
    png_dpi: int | None = None,
    caption: str | None = None,
    project_root: Path | None = None,
) -> dict[str, Path]:
    """Atomically export a pure-vector/image-embedded SVG + rsvg-convert PDF/PNG + .meta.json."""
    gen_path = Path(generator_script).resolve()
    base = Path(out_base)
    base.parent.mkdir(parents=True, exist_ok=True)
    repo = (project_root or find_project_root(gen_path)).resolve()
    spec = get_preset(preset)
    dpi = spec.png_dpi if png_dpi is None else png_dpi

    svg_path = base.with_suffix(".svg")
    cleaned = "\n".join(line.rstrip() for line in svg_text.splitlines()) + "\n"
    _atomic_write_text(svg_path, cleaned)

    outputs: dict[str, Path] = {"svg": svg_path}
    outputs_rel: dict[str, str] = {"svg": svg_path.name}

    rsvg = shutil.which("rsvg-convert")
    if rsvg is None:
        raise RuntimeError(
            "rsvg-convert is required to render PDF and PNG from pure-vector SVG. "
            "Install via `brew install librsvg` (macOS) or `apt install librsvg2-bin` (Linux)."
        )

    pdf_path = base.with_suffix(".pdf")
    pdf_bytes = subprocess.check_output([rsvg, "-f", "pdf", "--dpi-x=72", "--dpi-y=72", str(svg_path)])
    _atomic_write_bytes(pdf_path, pdf_bytes)
    outputs["pdf"] = pdf_path
    outputs_rel["pdf"] = pdf_path.name

    png_path = base.with_suffix(".png")
    target_px_w = max(int(round(width_cm / CM_PER_INCH * dpi)), 1200)
    png_bytes = subprocess.check_output([
        rsvg,
        "-f",
        "png",
        f"--width={target_px_w}",
        "--keep-aspect-ratio",
        f"--dpi-x={dpi}",
        f"--dpi-y={dpi}",
        str(svg_path),
    ])
    _atomic_write_bytes(png_path, png_bytes)
    outputs["png"] = png_path
    outputs_rel["png"] = png_path.name

    try:
        gen_rel = gen_path.relative_to(repo).as_posix()
    except ValueError:
        gen_rel = gen_path.name

    meta: dict[str, Any] = {
        "schema_version": "1.0",
        "figure_id": base.name,
        "figure_type": figure_type,
        "preset": preset,
        "theme": get_theme_name(),
        "width_cm": round(width_cm, 3),
        "height_cm": round(height_cm, 3),
        "dpi": dpi,
        "git_commit": _git_short_sha(repo),
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generator_script": gen_rel,
        "sources": _normalize_sources(sources, repo),
        "statistics": statistics or {},
        "outputs": outputs_rel,
        "panel_alignment": {"status": "SCHEMATIC_VECTOR"},
    }
    if caption is not None:
        meta["caption"] = caption.strip()
    meta_path = Path(f"{base}.meta.json")
    _atomic_write_text(meta_path, json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    outputs["meta"] = meta_path
    return outputs
