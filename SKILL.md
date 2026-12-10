---
name: sci-figure-workflow
description: >-
  Deterministic top-venue scientific figure workflow for academic journals, top conferences
  (Nature, NMI, Science, IEEE TPAMI/T-ITS/TIM, IJCV, CVPR, NeurIPS, ICML), Master/PhD theses,
  and academic slide decks. Use whenever creating, redesigning, skinning, or QA-auditing
  research charts, ablation plots, Pareto frontiers, slopegraphs, heatmaps, optical/physical
  schematics, or deep-learning/multimodal neural architecture diagrams. Defaults to the
  Classic Opaque Serif Academic style (pure white ground, zero translucent jelly backdrops,
  opaque flat modules with pure black crisp borders, single-point burnt-orange/crimson focal
  accents, unified Times New Roman + Songti serif typography), paired with 21 switchable
  publication palette themes, 27 curated real top-venue reference benchmarks, real-image-embedded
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
4. **Default Neural Architecture & Schematic Style — `Classic Opaque Serif Academic`** (full 9-dimension spec in `<SKILL_DIR>/references/STYLE_PROFILE_CLASSIC_OPAQUE.md` and visual wall in `<SKILL_DIR>/references/classic_opaque_style_gallery.png`):
   - Before drawing any architecture or mechanism figure, inspect `<SKILL_DIR>/references/classic_opaque_style_gallery.png` (12 core zero-jelly anchors led by `07 YOLOv10`, `08 InternImage`, and `11 RobustDet`) and the full 27-figure library (`01`–`27`).
   - **Pure white ground — ZERO translucent "jelly" backdrops**: Keep the canvas solid `#FFFFFF`. Never wrap columns or modality lanes in faint tinted/translucent pastel cards (3%–12% fills), soft drop shadows, neon glows, or linear gradients. Partition structure strictly via whitespace (`09 BEVFusion`, `11 RobustDet`), crisp vertical/horizontal dashed lines (`#000000`/`#595959`, `07 YOLOv10`, `10/26 RepViT`, `21 Swin`, `22 RepVGG`, `25 UniRepLKNet`), **white-interior** dashed repeat/stage frames (`fill="#FFFFFF"`), or delicate black curly braces `{` (`08 InternImage`, `23 RepLKNet`, `24 UniRepLKNet`).
   - **Opaque dual-register flat color hierarchy** (`opacity="1"`, `HSV S ≤ 0.82`):
     - *Macro frameworks* (`11 RobustDet`, `09 BEVFusion`): Authoritative solid dark hero modules with bold pure **`#FFFFFF`** text — burnt sienna `#BA5A24` (core innovation blocks, ≤ 2–3 per figure), deep Prussian navy `#1B4F7C` (primary/2D trapezoid backbone), olive green `#4A7734` (secondary/3D branch) — contrasted against flat light opaque transition/entry blocks (`#E6E6E6`, `#DCE8F7`, `#D9ECD0`, `#FFEBA1`, `#FFFFFF`) with crisp `#000000` borders (`0.88–1.02 pt`).
     - *Micro operator & re-parameterization blocks* (`07 YOLOv10`, `08 InternImage`, `10/26 RepViT`, `21–27`): Opaque flat pastel fills with pure `#000000` (or `#1F3864`) borders (`0.88 pt`, `rx = 0–2.6 pt`) mapped consistently by role (`#DCE8F7` `1×1`/linear/FFN/MLP, `#FDE4D0` DWConv, `#FFEBA1` LN/BN/downsample/align, `#DDD9F3` attention/spectral, `#D9ECD0`/`#E6E6E6` stage/SE), with **only the core innovation / zero-init layer** accented in `#F6C8C8` fill + `#A62020` bold border (`1.12–1.20 pt`) + `#8B1A1A` text (or solid `#F2A365` warm orange in side-by-side stacks).
   - **Unified academic serif typography — ZERO UI fonts & ZERO fake subscripts** (applies identically to **both** SVG diagrams and Matplotlib charts, excluding `ppt_16x9`):
     - Chinese manuscripts: **`'Times New Roman', 'Songti SC', 'SimSun', serif`** with **`Times New Roman` FIRST** so every Latin letter, digit, parenthesis, and punctuation glyph renders in true `Times New Roman` and only CJK glyphs fall back to Songti (Matplotlib `font.family="serif"`, `mathtext.fontset="stix"`). Never use `PingFang SC`, `Helvetica`, `Arial`, or `Calibri` in thesis/journal diagrams.
     - Ink polarity: Pure **`#000000`** for text, borders, axes, ticks, and main arrows on light/white ground (never faded Tailwind slate `#1E293B`/`#475569`); pure **`#FFFFFF`** on dark solid hero blocks; `#8B1A1A` on crimson focal callouts.
     - Math typography: Author SVGs in exact **1:1 printed `pt`** coordinates (`viewBox="0 0 W H"` matching `width="{W}pt"`). Italicize scalar/tensor variables and variable indices (*s, u, v, F, R, P, k, g*); keep operators, units, and descriptive subscripts upright (`Conv`, `BN`, `mm`, `2D`, `3D`, `fg`, `seg`, `out`, `0`). **Never** emit Unicode sub/superscript glyphs (`₀₁₂₃⁺⁻`); use `<tspan font-size="..." baseline-shift="-24%|34%">` (`≥ 4.82 pt`) in SVG and `$...$` STIX mathtext in Matplotlib.
   - **Sharp primitives, dual-color arrows & real-image grounding**:
     - Use **3-face flat-shaded isometric 3D cuboids** (no noisy chessboard gridlines), clean sharp trapezoids (backbones, white black-bordered RoI projections with 1 crimson keyword), crisp white black-bordered circle operators (`+`, `⊕`, `⊙`, `⊗`, `C`, `∪`), compact segmented token strips, white solid-bordered mathematical rule boxes (`08 InternImage`), and a single compact white dashed-bordered legend capsule (`11 RobustDet`).
     - Restrict arrows to pure `#000000` solid sharp arrows (main stream), `#A62020` solid sharp arrows (reliability/gating/gradient/critical path), optional `#595959` dashed arrows (training-only/auxiliary), and crisp hollow block arrows `⟹` (re-parameterization/algebraic folding). Add a white `width + 2.0 pt` halo under orthogonal wire crossovers and draw `T`-junction dots (`r = 1.45 pt`) *after* halos; never route a wire across a circle operator.
     - **Embed sharp real-image anchors** (`08`, `09`, `11`, `13`, `14`, `16`, `17`, `19`): embed crisp `rx = 0`, `0.80 pt` black-bordered input sensor crops, white-background 2.5D elevation/point-cloud renders, physical maps (`R_3D`, `P_fg`, genuine wavelet subbands), and candidate/output crops directly in the flow (no drop shadows or blurred neon borders). Keep box labels to **1–2 short lines**; put tensor shapes directly along arrows/cuboids/braces.
   - Match canvas width to structural complexity: compact 3–6 operator submodules use **single-column** (`8.0–8.9 cm`); multi-scale full networks use **double-column** (`16.1–18.2 cm`) layouts.
5. **Zero In-Canvas Prose & Zero SaaS Cards**:
   - Never place top/bottom explanatory banners, colored SaaS step pills (`1. Model Overall`), footnotes (`注：` / `Note:`), table cross-references (`Table I` / `见表 X`), long prose sentences, large rounded cards (`rx >= 8`), circled UI badges (`①②③`), or credit strings inside the image canvas. Put all explanations in the external caption.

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
Fix every reported `ERROR` or `WARN` (font `< 4.8 pt`, PDF text overlap collision, boundary clipping, unregistered neon saturation `S > 0.82`, in-canvas prose/banners, SHA-256 mismatch, defensive CYA caption phrasing, or schematic `Classic Opaque` drifts: `classic_ui_font`, `classic_fake_script`, `classic_svg_effects`, `classic_jelly_backdrop`, `classic_slate_ink`) until QA exits `0`.

### Step 5: Mandatory Multimodal Visual Eye-Check
Immediately inspect every rendered `.png` with `read_file` (or equivalent vision tool):
1. Verify zero label/curve/errorbar/legend collisions, crisp embedded image thumbnails, balanced whitespace, and clear luminance contrast.
2. On architecture/schematic figures, run the 8-point `Classic Opaque Serif Academic` check: solid `#FFFFFF` ground (zero translucent jelly backdrops), flat opaque fills (zero shadow/glow/gradient), zero UI sans-serif leakage (`PingFang SC`/`Arial`), `Times New Roman` rendered on all Latin/digits, zero Unicode fake subscripts (`₀₁₂₃⁺⁻`), pure `#000000`/`#FFFFFF` ink, single-point burnt-orange/crimson focal hierarchy, and clean haloed crossings with grid-free flat 3D cuboids.
3. Verify units, true minus signs (`−`), sample sizes, and statistical intervals match the source data and caption.
4. If any visual defect remains, fix the script, re-run Step 4 QA, and re-verify via `read_file` before delivery.
