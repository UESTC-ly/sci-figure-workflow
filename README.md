# `sci-figure-workflow` — Top-Venue Scientific Figure Workflow Skill

An AI-first, QA-gated scientific figure generation skill and Python engine (`sci_fig`) for **Claude Code**, **OpenAI Codex**, **Google Antigravity**, and standalone Python research pipelines.

Distilled from **27 real Open-Access figures** across *Nature*, *Nature Machine Intelligence*, *IEEE TPAMI*, *IJCV*, *ICCV*, *CVPR*, *NeurIPS*, *ICML*, and *ICRA*, `sci-figure-workflow` eliminates AI "translucent jelly-box / SaaS-card / PingFang UI font / all-bar-chart" habits. Its default architecture aesthetic (`Classic Opaque Serif Academic`, detailed in [`references/STYLE_PROFILE_CLASSIC_OPAQUE.md`](references/STYLE_PROFILE_CLASSIC_OPAQUE.md)) combines pure white grounds, opaque flat black-bordered blocks, single-point burnt-orange/crimson highlights, and unified `Times New Roman` (+ `Songti SC` for CJK) serif typography — alongside **21 one-click switchable venue color themes**, **real-image-embedded vector neural architecture SVGs**, **1.5 pt multi-panel alignment**, **SHA-256 data provenance**, and **automated PyMuPDF + SVG quality assurance**.

---

## Visual Showcases

### 1. 21 Built-in Switchable Publication Themes (14 Muted + 7 Classic Journal Vivid)
![21 Publication Palette Themes](references/palette_themes_showcase.png)

### 2. Preferred `Classic Opaque Serif Academic` Architecture Anchors (12 Zero-Jelly Benchmarks)
![Classic Opaque Serif Academic Style Gallery](references/classic_opaque_style_gallery.png)

### 3. 22 Curated Computer Vision & Neural Network Top-Venue Reference Benchmarks
![CS & Neural Network Top-Venue Gallery](references/cs_nn_references_gallery.png)

*(Full 27-figure analysis, DOIs/arXiv IDs, and the 10 core design rules are documented in [`references/REFERENCES.md`](references/REFERENCES.md); the complete 9-dimension architecture & typography profile lives in [`references/STYLE_PROFILE_CLASSIC_OPAQUE.md`](references/STYLE_PROFILE_CLASSIC_OPAQUE.md).)*

---

## Key Capabilities

- **21 One-Click Venue Color Themes** (`set_theme("<name>")` or `SCI_FIG_THEME=<name>`):
  - **Group A — Cool Muted (7)**: `nmi_steel` *(default)*, `nature_gigapath`, `science_slate`, `economist_cyan`, `nature_physics`, `cvpr_pastel`, `mono_focus`
  - **Group B — Warm / Botanical / CVD Muted (7)**: `lancet_botanical`, `cell_terracotta`, `nejm_burgundy`, `morandi_oat`, `plum_sage`, `okabe_muted`, `nordic_ink`
  - **Group C — Classic Vivid Journal Originals (7)**: `npg_classic`, `aaas_classic`, `lancet_classic`, `nejm_classic`, `nmi_vibrant`, `ieee_okabe`, `jama_bold`
- **Real-Image-Embedded Vector Architecture Primitives (`sci_fig.primitives`)**:
  - Inspired by *Vision Mamba* (ICML'24), *MambaVision* (CVPR'25), *VMamba* (NeurIPS'24), and *OverLoCK* (CVPR'25): embed lossless inline sensor crops, sliced patch token strips (`patch_token_strip`), and output response heatmaps (`embedded_image_box`) directly inside editable-text SVGs alongside 3D feature cuboids, downsampling trapezoids, and theme-synced pastel zones.
- **9 Exact Physical Column Presets (`sci_fig.presets`)**:
  - `thesis_cn` (`16.1 cm`), `thesis_cn_single` (`8.0 cm`), `ieee_single` (`8.89 cm`), `ieee_double` (`18.19 cm`), `cvpr_single` (`8.30 cm`), `cvpr_double` (`17.40 cm`), `journal_en` (`8.90 cm`), `journal_en_double` (`18.00 cm`), `ppt_16x9` (`25.40 cm`).
- **Automated Blocking QA Engine (`python -m sci_fig.qa`)**:
  - Verifies editable `<text>` SVG nodes, `1.5 pt` multi-panel alignment, physical PDF page width, font legibility (`>= 4.8 pt`), boundary clipping, pairwise text overlap collisions (PyMuPDF), `600 DPI` PNG resolution, `.meta.json` source SHA-256 integrity, anti-SaaS card/banner rules, and anti-defensive caption linting.
- **External 3D & Scientific Engine Bridge (`sci_fig.external_engines`)**:
  - Auto-detects headless MATLAB, GNU Octave, Blender, ParaView, CloudCompare, Inkscape, PyVista, and Open3D, and composites bare 600 DPI renders into unified multi-panel figures.

---

## Installation (Global Skill Across All AI Coding Agents)

Clone into `~/.agents/skills/` and symlink for Antigravity / Claude Code:

```bash
git clone https://github.com/UESTC-ly/sci-figure-workflow.git ~/.agents/skills/sci-figure-workflow

# Claude Code (if ~/.claude/skills is not already symlinked to ~/.agents/skills)
mkdir -p ~/.claude/skills
ln -snf ~/.agents/skills/sci-figure-workflow ~/.claude/skills/sci-figure-workflow

# Google Antigravity
mkdir -p ~/.gemini/config/skills
ln -snf ~/.agents/skills/sci-figure-workflow ~/.gemini/config/skills/sci-figure-workflow

# Initialize isolated Python environment via uv
uv sync --project ~/.agents/skills/sci-figure-workflow
```

> **System dependency for pure-SVG -> PDF/PNG export**: `librsvg` (`brew install librsvg` on macOS, `sudo apt install librsvg2-bin` on Ubuntu/Debian).

---

## Quickstart CLI

```bash
# 1. Run end-to-end smoke test (all 21 themes + 3 templates + SVG image embedding + QA gate)
uv run --project ~/.agents/skills/sci-figure-workflow python \
  ~/.agents/skills/sci-figure-workflow/tests/smoke_test.py

# 2. Scaffold a new figure script (quantitative or schematic)
uv run --project ~/.agents/skills/sci-figure-workflow python -m sci_fig.new_figure \
  --id fig2_overview --preset ieee_double --theme nordic_ink --kind schematic --out ./fig2_overview.py

# 3. Render with global one-click theme switching
SCI_FIG_THEME=nordic_ink uv run --project ~/.agents/skills/sci-figure-workflow python ./fig2_overview.py --qa

# 4. Audit an entire figure directory strictly
uv run --project ~/.agents/skills/sci-figure-workflow python -m sci_fig.qa ./figures --recursive --strict
```

---

## Repository Structure

```text
sci-figure-workflow/
├── SKILL.md                  # Universal AI Agent 5-step QA-gated figure protocol
├── agents/openai.yaml        # OpenAI Codex / Agent skill interface descriptor
├── pyproject.toml            # Isolated uv package definition (`sci_fig`)
├── sci_fig/                  # Core Python library & CLI tools
│   ├── palette.py            # 21 curated venue color themes & Focus/Factorial styles
│   ├── presets.py            # 9 journal / conference / thesis / 16:9 physical presets
│   ├── primitives.py         # Vector & real-image-embedded SVG architecture primitives
│   ├── data_binding.py       # Read-only JSON/CSV loaders, SHA-256 provenance & Student-t CI
│   ├── layout.py             # Physical cm canvas & 1.5 pt panel alignment gate
│   ├── export.py             # Atomic .svg + .pdf + 600 DPI .png + .meta.json exporter
│   ├── external_engines.py   # Headless MATLAB / Blender / ParaView / Open3D bridge
│   ├── new_figure.py         # One-command AI figure script scaffolder
│   └── qa.py                 # Automated SVG + PyMuPDF + caption QA CLI
├── references/               # 20 Open-Access top-venue benchmarks & 21-theme posters
├── templates/                # 3 ready-to-run templates (factorial+forest, image-SVG, Pareto)
└── tests/smoke_test.py       # End-to-end verification suite
```

## License

Code and workflow documentation are released under the [MIT License](LICENSE). Curated reference figures in `references/01_*.png`–`20_*.png` retain their original CC BY 4.0 / arXiv Open Access attributions listed in [`references/REFERENCES.md`](references/REFERENCES.md).
