---
name: sci-figure-workflow
description: >-
  Deterministic top-venue scientific figure workflow for academic journals, top conferences
  (Nature, NMI, Science, IEEE TPAMI/T-ITS/TIM, IJCV, CVPR, NeurIPS, ICML), Master/PhD theses,
  and academic slide decks. Use whenever creating, redesigning, skinning, or QA-auditing
  research charts, ablation plots, Pareto frontiers, slopegraphs, heatmaps, optical/physical
  schematics, or deep-learning/multimodal neural architecture diagrams. Provides 21 switchable
  publication palette themes, 20 curated real top-venue reference benchmarks, real-image-embedded
  SVG architecture primitives, 1.5 pt panel alignment, external 3D/MATLAB/Blender compositing,
  and an automated PyMuPDF/SVG QA gate.
---

# Top-Venue Scientific Figure Workflow (`sci-figure-workflow`)

Execute every scientific plotting, redesign, or figure-auditing task through the deterministic **5-step QA-gated loop** below. Locate this skill directory (`<SKILL_DIR>`) at `~/.agents/skills/sci-figure-workflow` (also symlinked at `~/.gemini/config/skills/sci-figure-workflow`).

## Core Aesthetic & Engineering Guardrails

1. **Read-Only Data Binding & SHA-256 Provenance**:
   - Never modify frozen experimental archives or hardcode hand-copied numbers in quantitative scripts. Load JSON/CSV sources via `sci_fig.load_json_dataset()` / `load_csv_dataset()` so SHA-256 digests are recorded in `.meta.json` and verified by `sci_fig.qa`.
2. **21 Curated Venue Themes & Three-Tier Luminance Contrast** (see `<SKILL_DIR>/references/REFERENCES.md` & `<SKILL_DIR>/references/palette_themes_showcase.png`):
   - Limit each chart to **≤ 2 main hues + neutral grayscale** (Focus + Grayscale for multi-baseline comparisons; 2 hues × 2 lightness steps via `get_factorial_styles()` for 2×2 factorials).
   - Establish **three-tier luminance contrast** inside every figure (primary focus hue + dark charcoal/secondary + alert accent + ultra-pale fill) so muted themes (such as `nordic_ink`) never look flat or washed out.
   - Switch among all **21 built-in themes** via `set_theme("<name>")` or `SCI_FIG_THEME=<name>`:
     - **Group A · Cool Muted (7)**: `nmi_steel` (default), `nature_gigapath`, `science_slate`, `economist_cyan`, `nature_physics`, `cvpr_pastel`, `mono_focus`
     - **Group B · Warm / Botanical / CVD Muted (7)**: `lancet_botanical`, `cell_terracotta`, `nejm_burgundy`, `morandi_oat`, `plum_sage`, `okabe_muted`, `nordic_ink`
     - **Group C · Classic Vivid Journal Originals (7)**: `npg_classic`, `aaas_classic`, `lancet_classic`, `nejm_classic`, `nmi_vibrant`, `ieee_okabe`, `jama_bold`
3. **Chart Idiom Diversity (Break the "All-Bar-Chart" Habit)**:
   - Bars must be **borderless** (`edgecolor="none"`) with hairline spines (`0.65 pt`). On dense grouped bars (`≥ 8` narrow bars), use clean bars + `±1 SD` error bars without cluttered white scatter dots.
   - Never overlay a twin-axis line across bars when metrics span disparate scales (e.g., F1 90%+ vs ECE 0–8%); use **shared-X stacked subpanels** + lollipops instead.
   - Route data structures to richer idioms across consecutive sections:
     - Ordered severity / parameter sweep → **Error-ribbon trajectory** or **2D phase-space vector shift**
     - Dual operating budgets / before–after pairs → **Slopegraph** or **Paired dumbbell**
     - Component ablation / multi-order-of-magnitude error → **Diverging Δ-lollipop** or **Log lollipop**
     - Category × Method matrix → **Annotated heatmap**
     - Latency / Throughput / FAR trade-off → **Operating envelope** or **Pareto frontier**
4. **Neural Architecture Diagrams (Real-Image Embedding + Proportional Geometry + Single-Point Highlight)**:
   - Before drawing an architecture figure, visually inspect matching benchmarks in `<SKILL_DIR>/references/` (`cs_nn_references_gallery.png` and `01_*.png`–`20_*.png`).
   - **Embed real images inside the network flow** (`13 VMamba`, `14 Vision Mamba`, `17 MambaVision`, `19 OverLoCK`): use `sci_fig.primitives.embedded_image_box()` and `patch_token_strip()` to place authentic input sensor frames, sliced patch token strips, intermediate physical maps, and output prediction heatmaps/RoI overlays directly inside the SVG rather than purely empty geometric boxes.
   - Match canvas width to structural complexity: compact 3–6 operator submodules use **single-column** (`8.0–8.9 cm`); multi-scale full networks use **double-column** (`16.1–18.2 cm`) macro–micro layouts with proportional stage heights (`H/4 → H/16`), downsampling trapezoids, and single-point color highlighting on the core innovation block.
5. **Zero In-Canvas Prose & Zero SaaS Cards**:
   - Never place top/bottom explanatory banners, footnotes (`注：` / `Note:`), table cross-references (`Table I` / `见表 X`), long prose sentences, large rounded cards (`rx >= 8`), circled UI badges (`①②③`), figure titles, or credit strings inside the image canvas. Put all explanations in the external caption.

---

## 5-Step Deterministic Execution Loop

### Step 1: Pick Venue Preset & Scaffold Script
Choose an exact physical column preset (`thesis_cn` 16.1 cm, `thesis_cn_single` 8.0 cm, `ieee_single` 8.89 cm, `ieee_double` 18.19 cm, `cvpr_single` 8.30 cm, `cvpr_double` 17.40 cm, `journal_en` 8.90 cm, `journal_en_double` 18.00 cm, `ppt_16x9` 25.40 cm):

```bash
uv run --project ~/.agents/skills/sci-figure-workflow python -m sci_fig.new_figure \
  --id <fig_id> --preset <preset> --theme <theme> --kind <quantitative|schematic> --out <script.py>
```
See `<SKILL_DIR>/templates/tpl_01_factorial_and_forest.py`, `tpl_02_neural_arch_svg.py`, and `tpl_03_pareto_and_trajectory.py` for complete blueprints.

### Step 2: Bind Data, External 3D/Physical Engines & Theme Styling
- Quantitative figures: bind frozen JSON/CSV via `sci_fig.load_json_dataset()` / `load_csv_dataset()`.
- 3D point clouds, fitted surfaces, optical ray-tracing, wavelets, or CAD schematics: do not settle for crude Matplotlib `mplot3d`. Check local engines first:
  ```bash
  uv run --project ~/.agents/skills/sci-figure-workflow python -m sci_fig.external_engines --check
  ```
  Render clean white-background 600 DPI bare panels via headless MATLAB / Octave / Blender / ParaView / PyVista / Open3D (never raw GUI window screenshots), then composite with `sci_fig.external_engines.compose_external_panels()`.

### Step 3: Enforce 1.5 pt Panel Alignment & Atomic Multi-Format Export
- Call `assert_panel_alignment(fig, tolerance_pt=1.5)` on every multi-panel Matplotlib figure before export.
- Call `export_figure(..., caption=CAPTION)` or `export_svg_document(..., caption=CAPTION)` to atomically emit `.svg` (editable `<text>`), `.pdf` (Type-42 vector fonts), `600 DPI .png`, and `.meta.json`.

### Step 4: Run Automated QA Gate (Blocking)
```bash
uv run --project ~/.agents/skills/sci-figure-workflow python -m sci_fig.qa <out_base_or_dir> --preset <preset>
```
Fix every reported `ERROR` or `WARN` (font `< 4.8 pt`, PDF text overlap collision, boundary clipping, unregistered neon saturation `S > 0.82`, in-canvas prose/banners, SHA-256 mismatch, or defensive CYA caption phrasing) until QA exits `0`.

### Step 5: Mandatory Multimodal Visual Eye-Check
Immediately inspect every rendered `.png` with `read_file` (or equivalent vision tool):
1. Verify zero label/curve/errorbar/legend collisions, crisp embedded image thumbnails, balanced whitespace, and clear three-tier luminance contrast.
2. Verify units, true minus signs (`−`), sample sizes, and statistical intervals match the source data and caption.
3. If any visual defect remains, fix the script, re-run Step 4 QA, and re-verify via `read_file` before delivery.
