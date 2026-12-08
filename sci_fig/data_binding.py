"""Read-only frozen-data loaders, SHA-256 provenance binding, and statistical helpers.

Enforces zero hand-copied numbers in quantitative plots: every chart reads directly
from JSON/CSV/TSV source files and records cryptographic SHA-256 digests in `.meta.json`.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scipy import stats as scipy_stats


def find_project_root(start: Path | None = None) -> Path:
    """Locate the enclosing Git / project root, falling back to CWD."""
    cur = (start or Path.cwd()).resolve()
    if cur.is_file():
        cur = cur.parent
    for parent in (cur, *cur.parents):
        if (parent / ".git").exists() or (parent / "pyproject.toml").is_file():
            return parent
    return cur


def file_sha256(path: Path) -> str:
    """Compute hex SHA-256 digest of a file without modifying it."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass(frozen=True)
class SourceRef:
    rel_path: str
    sha256: str


@dataclass(frozen=True)
class LoadedDataset:
    name: str
    data: Any
    sources: tuple[SourceRef, ...]
    description: str = ""


def make_source_ref(path: str | Path, root: Path | None = None) -> SourceRef:
    """Build a verified SourceRef (relative path + SHA-256) for provenance tracking."""
    p = Path(path).resolve()
    if not p.is_file():
        raise FileNotFoundError(f"Data source not found: {p}")
    base = (root or find_project_root(p)).resolve()
    try:
        rel = p.relative_to(base).as_posix()
    except ValueError:
        rel = p.as_posix()
    return SourceRef(rel_path=rel, sha256=file_sha256(p))


def load_json_dataset(
    path: str | Path,
    *,
    name: str | None = None,
    description: str = "",
    root: Path | None = None,
) -> LoadedDataset:
    """Read a JSON result file read-only and attach its SHA-256 SourceRef."""
    p = Path(path).resolve()
    payload = json.loads(p.read_text(encoding="utf-8"))
    ref = make_source_ref(p, root=root)
    return LoadedDataset(
        name=name or p.stem,
        data=payload,
        sources=(ref,),
        description=description,
    )


def load_csv_dataset(
    path: str | Path,
    *,
    name: str | None = None,
    delimiter: str = ",",
    description: str = "",
    root: Path | None = None,
) -> LoadedDataset:
    """Read a CSV/TSV result table read-only and attach its SHA-256 SourceRef."""
    p = Path(path).resolve()
    with p.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter=delimiter))
    ref = make_source_ref(p, root=root)
    return LoadedDataset(
        name=name or p.stem,
        data=rows,
        sources=(ref,),
        description=description,
    )


# ---------------------------------------------------------------------------
# Publication statistical helpers (sample SD, Student-t 95% CI, paired CI)
# ---------------------------------------------------------------------------
def mean_sd(values: Sequence[float]) -> tuple[float, float]:
    """Return (mean, sample_sd) with ddof=1 for n >= 2."""
    vals = [float(v) for v in values]
    if not vals:
        raise ValueError("mean_sd received an empty sequence.")
    m = statistics.fmean(vals)
    sd = statistics.stdev(vals) if len(vals) >= 2 else 0.0
    return m, sd


def student_t_ci95(values: Sequence[float]) -> tuple[float, float, float]:
    """Return (mean, ci_low, ci_high) using two-sided 95% Student-t interval."""
    vals = [float(v) for v in values]
    n = len(vals)
    if n == 0:
        raise ValueError("student_t_ci95 received an empty sequence.")
    m, sd = mean_sd(vals)
    if n < 2 or sd == 0.0:
        return m, m, m
    t_crit = float(scipy_stats.t.ppf(0.975, df=n - 1))
    half = t_crit * sd / math.sqrt(n)
    return m, m - half, m + half


def paired_diff_ci95(
    after: Sequence[float],
    before: Sequence[float],
) -> dict[str, float]:
    """Compute paired difference mean, SD, two-sided 95% Student-t CI, and p-value."""
    a = [float(x) for x in after]
    b = [float(x) for x in before]
    if len(a) != len(b) or not a:
        raise ValueError("paired_diff_ci95 requires two non-empty sequences of equal length.")
    diffs = [x - y for x, y in zip(a, b)]
    mean_d, lo, hi = student_t_ci95(diffs)
    _, sd_d = mean_sd(diffs)
    p_val = float(scipy_stats.ttest_rel(a, b).pvalue) if len(diffs) >= 2 and sd_d > 0 else 1.0
    return {
        "n": float(len(diffs)),
        "mean_diff": mean_d,
        "sd_diff": sd_d,
        "ci95_low": lo,
        "ci95_high": hi,
        "p_value": p_val,
    }
