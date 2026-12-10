"""Colorblind-safe academic palette library (22 switchable top-venue themes: 15 muted/classic + 7 vivid).

Default theme `classic_opaque` matches `primitives.CLASSIC_OPAQUE_COLORS` verbatim so quantitative
charts share the exact deep-navy, olive, burnt-terracotta, academic-crimson, and pure-black ink
register of `Classic Opaque Serif Academic` architecture diagrams across an entire manuscript.

Groups:
    - cool      (7 themes): Muted cool blues / indigo / engineering palettes (HSV S <= 0.53)
    - warm_bio  (7 themes): Muted botanical / warm earth / burgundy / plum / CVD-safe palettes (HSV S <= 0.57)
    - vivid     (7 themes): Iconic crisp/vivid journal palettes (NPG, AAAS, Lancet, NEJM, NMI, Okabe-Ito, JAMA)

Design principles distilled from `references/REFERENCES.md` (20 real Nature/NMI/TPAMI/IJCV/NeurIPS/ICML/CVPR figures):
1. Restrained hue budget per chart: <= 2 main hues + neutral grayscale (never 5 competing hues),
   while maintaining 3-tier luminance contrast (primary focus + charcoal/secondary + alert + pale background).
2. Borderless bars (`edgecolor="none"`) with hairline spines and soft backgrounds.
3. 2x2 factorial encoding (Model A / Model B x Baseline / +Intervention): 2 hues x 2 lightness steps.

Switching themes globally without touching plot code:
    - In Python:  from sci_fig import set_theme; set_theme("nordic_ink")
    - Via env:    SCI_FIG_THEME=nordic_ink uv run python ...
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass

THEME_META: dict[str, dict[str, str]] = {
    # --- Group A: Cool / Classic Muted Journal & Engineering (8 themes) ---
    "classic_opaque": {
        "group": "cool",
        "tier": "经典出版",
        "label_zh": "经典实色出版（默认 · 与架构图同源）",
        "label_en": "Classic Opaque Academic (Default · Matches Schematics)",
        "inspiration": "RobustDet / InternImage / YOLOv10 / IEEE TPAMI",
        "best_for": "全篇架构图与统计图严格统一色系：深藏蓝 #1B4F7C + 橄榄绿 #4A7734 + 焦赭橙 #BA5A24 + 深绯红 #A62020 + 纯黑坐标轴",
    },
    "nmi_steel": {
        "group": "cool",
        "tier": "低饱和",
        "label_zh": "NMI 钢蓝 / 雾绿",
        "label_en": "NMI Steel & Sage",
        "inspiration": "Nature Machine Intelligence / IEEE T-ITS",
        "best_for": "学位论文与 IEEE 工程期刊通用主配色；冷静理性、层次清晰",
    },
    "nature_gigapath": {
        "group": "cool",
        "tier": "低饱和",
        "label_zh": "Nature 靛灰 / 藕荷 / 浅米",
        "label_en": "Nature Indigo & Sand",
        "inspiration": "Nature 2024 Prov-GigaPath (Fig. 2)",
        "best_for": "顶刊主刊质感；多基线柔和渐变、视觉重心紧锁深靛灰 Ours",
    },
    "science_slate": {
        "group": "cool",
        "tier": "低饱和",
        "label_zh": "Science 岩青 / 砖红",
        "label_en": "Science Slate & Brick",
        "inspiration": "Science / AAAS & IEEE TIM / T-ASE",
        "best_for": "光学硬件、仪器测量、精度容限与异常警示强对比场景",
    },
    "economist_cyan": {
        "group": "cool",
        "tier": "低饱和",
        "label_zh": "经济学人 雾青 / 绛红",
        "label_en": "Economist Mist Cyan & Crimson",
        "inspiration": "The Economist Data Graphics",
        "best_for": "现代信息图审美；折线图、坡度图与连续包络曲线",
    },
    "nature_physics": {
        "group": "cool",
        "tier": "低饱和",
        "label_zh": "Nature Physics 深海青 / 琥珀金",
        "label_en": "Nature Physics Ocean & Amber",
        "inspiration": "Nature Physics / Nature Photonics / Optics",
        "best_for": "光学、物理场、雷达信号与冷暖互补双流对比",
    },
    "cvpr_pastel": {
        "group": "cool",
        "tier": "低饱和",
        "label_zh": "CVPR 浅粉彩（架构 / PPT）",
        "label_en": "CVPR / NeurIPS Soft Pastel",
        "inspiration": "YOLOv10 / RT-DETR / Grounding DINO",
        "best_for": "神经网络宏—微架构图、多分支模块解剖与答辩演示",
    },
    "mono_focus": {
        "group": "cool",
        "tier": "低饱和",
        "label_zh": "极简冷灰阶 + 单点钢蓝",
        "label_en": "Mono Cool Gray + Steel Focus",
        "inspiration": "NMI 2024 CancerFM (Fig. 2c–f, Fig. 4)",
        "best_for": "多基线 SOTA 强聚焦对比；黑白激光打印 100% 保持层次",
    },
    # --- Group B: Botanical / Warm / Editorial Muted (7 themes) ---
    "lancet_botanical": {
        "group": "warm_bio",
        "tier": "低饱和",
        "label_zh": "松黛绿 / 灰橄榄 / 赤陶",
        "label_en": "Botanical Pine & Terracotta",
        "inspiration": "Nature Methods / Ecological & Medical",
        "best_for": "低疲劳护眼色调；长篇论文多图连排与答辩大屏",
    },
    "cell_terracotta": {
        "group": "warm_bio",
        "tier": "低饱和",
        "label_zh": "Cell 暖赤陶 / 远山青灰",
        "label_en": "Cell Terracotta & Mountain Slate",
        "inspiration": "Cell / Nature Communications",
        "best_for": "打破全篇冷色调；暖主冷辅，在评审视觉中辨识度极高",
    },
    "nejm_burgundy": {
        "group": "warm_bio",
        "tier": "低饱和",
        "label_zh": "NEJM 雾酒红 / 静谧藏青",
        "label_en": "NEJM Dusty Burgundy & Navy",
        "inspiration": "New England Journal of Medicine (muted)",
        "best_for": "典雅沉稳、权威感强；核心压轴主图与统计森林图",
    },
    "morandi_oat": {
        "group": "warm_bio",
        "tier": "低饱和",
        "label_zh": "莫兰迪 焦糖燕麦 / 雾灰蓝",
        "label_en": "Morandi Caramel Oat & Fog Blue",
        "inspiration": "Editorial / Nordic Design Monograph",
        "best_for": "极低视觉刺激、画册质感；综述框架图与答辩 PPT",
    },
    "plum_sage": {
        "group": "warm_bio",
        "tier": "低饱和",
        "label_zh": "Nature Biotech 雾梅紫 / 鼠尾草",
        "label_en": "Plum Slate & Sage Green",
        "inspiration": "Nature Biotechnology / Nature Biomedical Eng.",
        "best_for": "小众高级不撞色，与常见蓝绿论文图拉开视觉记忆点",
    },
    "okabe_muted": {
        "group": "warm_bio",
        "tier": "低饱和",
        "label_zh": "Okabe-Ito 柔和色盲安全版",
        "label_en": "Okabe-Ito Muted Universal",
        "inspiration": "Okabe & Ito (2008) desaturated for print",
        "best_for": "全类型色觉缺陷 100% 可区分且不刺眼，最稳妥跨色相方案",
    },
    "nordic_ink": {
        "group": "warm_bio",
        "tier": "低饱和",
        "label_zh": "极简暖灰阶 + 单点陶金",
        "label_en": "Nordic Warm Gray + Amber Focus",
        "inspiration": "Tufte / Financial Times Minimalism",
        "best_for": "暖灰阶 + 暖陶金聚焦（配合深炭灰与暗红棕形成三层明暗反差）",
    },
    # --- Group C: Classic Vivid / High-Distinction Top-Journal Palettes (7 themes) ---
    "npg_classic": {
        "group": "vivid",
        "tier": "顶刊明快",
        "label_zh": "Nature (NPG) 经典原色",
        "label_en": "Nature Publishing Group (ggsci NPG)",
        "inspiration": "Nature / Nature Comms (ggsci::pal_npg)",
        "best_for": "学术界最经典高辨识度 Nature 系配色：钴蓝 + 翡翠青 + 珊瑚红",
    },
    "aaas_classic": {
        "group": "vivid",
        "tier": "顶刊明快",
        "label_zh": "Science (AAAS) 经典原色",
        "label_en": "Science / AAAS (ggsci AAAS)",
        "inspiration": "Science / Science Advances (ggsci::pal_aaas)",
        "best_for": "锐利有力、打印反差极佳：深靛蓝 + 翠绿 + 猩红警示",
    },
    "lancet_classic": {
        "group": "vivid",
        "tier": "顶刊明快",
        "label_zh": "Lancet 柳叶刀经典原色",
        "label_en": "The Lancet (ggsci Lancet)",
        "inspiration": "The Lancet / Lancet Digital Health",
        "best_for": "权威强对比：皇家蓝 + 孔雀青 + 柳叶刀红，答辩投影极醒目",
    },
    "nejm_classic": {
        "group": "vivid",
        "tier": "顶刊明快",
        "label_zh": "NEJM 经典蓝 / 朱红 / 金",
        "label_en": "NEJM Classic (ggsci NEJM)",
        "inspiration": "New England Journal of Medicine",
        "best_for": "明快利落的蓝-朱红-琥珀金三元色，多曲线/消融图极清晰",
    },
    "nmi_vibrant": {
        "group": "vivid",
        "tier": "顶刊明快",
        "label_zh": "NMI 2024 亮蓝 + 灰阶聚焦",
        "label_en": "NMI Vibrant Azure + Grayscale",
        "inspiration": "NMI 2024 CancerFM (Fig. 2c–f original hex)",
        "best_for": "直接复刻 NMI 真图：鲜明主蓝/青 + 冷静灰阶基线，焦点感极强",
    },
    "ieee_okabe": {
        "group": "vivid",
        "tier": "顶刊明快",
        "label_zh": "IEEE / CVPR Okabe-Ito 原版",
        "label_en": "Okabe-Ito Classic (IEEE / CVPR)",
        "inspiration": "Okabe & Ito (2008) / Nature Methods guideline",
        "best_for": "CVPR / NeurIPS / IEEE 推荐原版色盲安全高清晰配色",
    },
    "jama_bold": {
        "group": "vivid",
        "tier": "顶刊明快",
        "label_zh": "JAMA 明快深青 / 亮琥珀",
        "label_en": "JAMA Bold Teal & Amber",
        "inspiration": "JAMA / IEEE TPAMI / Photonics",
        "best_for": "高辨识度冷暖互补：深海青 + 亮琥珀 + 绯红阈值线",
    },
}

THEMES: dict[str, dict[str, str]] = {
    "classic_opaque": {
        "navy": "#1B4F7C", "navy_tint": "#9ABCE0", "navy_light": "#E8F0F8",
        "teal": "#4A7734", "teal_tint": "#BBD5AE", "teal_light": "#ECF3E8",
        "ochre": "#BA5A24", "ochre_light": "#F9EAE0",
        "crimson": "#A62020", "crimson_tint": "#E8BDBD", "crimson_light": "#F8EAEA",
        "purple": "#6F6A9A", "purple_light": "#EFEFF8",
        "slate": "#5C87B2", "slate_light": "#EBF2F8",
        "gray": "#CFCFCF", "gray_mid": "#8C8C8C", "gray_dark": "#595959", "gray_light": "#F2F2F2",
        "ink": "#000000", "spine": "#000000", "sub": "#262626", "grid": "#E5E7EB", "zero_line": "#666666",
    },
    "nmi_steel": {
        "navy": "#4E79A7", "navy_tint": "#C5D4E2", "navy_light": "#EDF3F8",
        "teal": "#72A69B", "teal_tint": "#D5E3DF", "teal_light": "#EFF6F4",
        "ochre": "#D4A97D", "ochre_light": "#F8F2EC",
        "crimson": "#C27672", "crimson_tint": "#E6C6C4", "crimson_light": "#F7EFEF",
        "purple": "#988AB0", "purple_light": "#F3F1F7",
        "slate": "#A6B5C3", "slate_light": "#F1F4F7",
        "gray": "#C4CBD3", "gray_mid": "#949DA8", "gray_dark": "#5E6773", "gray_light": "#F3F5F7",
        "ink": "#26323F", "spine": "#4B5563", "sub": "#5A6573", "grid": "#EDF1F5", "zero_line": "#7B8591",
    },
    "nature_gigapath": {
        "navy": "#3D4063", "navy_tint": "#C6C8DA", "navy_light": "#EFEFF5",
        "teal": "#858AAD", "teal_tint": "#DCDDE8", "teal_light": "#F2F2F7",
        "ochre": "#DECBB2", "ochre_light": "#F7F3EC",
        "crimson": "#B48697", "crimson_tint": "#E2CFD6", "crimson_light": "#F6F0F2",
        "purple": "#9F87A3", "purple_light": "#F3EFF5",
        "slate": "#A9ACB8", "slate_light": "#F1F2F5",
        "gray": "#CCCAD0", "gray_mid": "#9C9AA4", "gray_dark": "#62606C", "gray_light": "#F4F3F6",
        "ink": "#252634", "spine": "#4D4E5E", "sub": "#636475", "grid": "#EFEFF3", "zero_line": "#7E7F8F",
    },
    "science_slate": {
        "navy": "#426F8B", "navy_tint": "#C1D3DF", "navy_light": "#ECF2F6",
        "teal": "#6E919B", "teal_tint": "#D3DFE3", "teal_light": "#EFF4F5",
        "ochre": "#C7A670", "ochre_light": "#F7F1E7",
        "crimson": "#B8645C", "crimson_tint": "#E3C1BD", "crimson_light": "#F6ECEB",
        "purple": "#8B80A3", "purple_light": "#F1EFF5",
        "slate": "#9EB0BC", "slate_light": "#EFF3F5",
        "gray": "#C2C8CD", "gray_mid": "#9099A1", "gray_dark": "#5A636B", "gray_light": "#F2F4F6",
        "ink": "#1F2A33", "spine": "#46525C", "sub": "#5B6770", "grid": "#ECEFF2", "zero_line": "#75808A",
    },
    "economist_cyan": {
        "navy": "#477A8C", "navy_tint": "#C6D8DF", "navy_light": "#EDF4F6",
        "teal": "#7D99A6", "teal_tint": "#D9E3E8", "teal_light": "#F1F5F7",
        "ochre": "#C4AE8A", "ochre_light": "#F6F2EB",
        "crimson": "#B25B5B", "crimson_tint": "#E4C4C4", "crimson_light": "#F7EEEE",
        "purple": "#8086A3", "purple_light": "#F0F1F6",
        "slate": "#A4B2B9", "slate_light": "#F0F3F5",
        "gray": "#C8CDD0", "gray_mid": "#949B9F", "gray_dark": "#596064", "gray_light": "#F2F4F5",
        "ink": "#1E282D", "spine": "#4B565C", "sub": "#5F6B71", "grid": "#ECF0F2", "zero_line": "#78848A",
    },
    "nature_physics": {
        "navy": "#3F6F7B", "navy_tint": "#C2D5DA", "navy_light": "#ECF3F5",
        "teal": "#C29B61", "teal_tint": "#EAE0CC", "teal_light": "#F8F4EC",
        "ochre": "#8FA69B", "ochre_light": "#F0F5F2",
        "crimson": "#B56C66", "crimson_tint": "#E3C6C3", "crimson_light": "#F7EFEF",
        "purple": "#75809C", "purple_light": "#EFF1F6",
        "slate": "#9EB1B7", "slate_light": "#EFF3F4",
        "gray": "#C6CBCD", "gray_mid": "#939A9E", "gray_dark": "#596165", "gray_light": "#F2F4F5",
        "ink": "#1E2B2F", "spine": "#465458", "sub": "#5B6A6E", "grid": "#ECF0F1", "zero_line": "#768488",
    },
    "cvpr_pastel": {
        "navy": "#5D87B5", "navy_tint": "#CEE0F2", "navy_light": "#EFF5FC",
        "teal": "#6FA99C", "teal_tint": "#D1E8E2", "teal_light": "#EFF8F5",
        "ochre": "#D9AA78", "ochre_light": "#FAF1E6",
        "crimson": "#CA7E78", "crimson_tint": "#EED0CD", "crimson_light": "#FAF0EF",
        "purple": "#9586B8", "purple_light": "#F2EFF9",
        "slate": "#AAB9C8", "slate_light": "#F1F5F8",
        "gray": "#CBD1D8", "gray_mid": "#9BA3AE", "gray_dark": "#646D78", "gray_light": "#F4F6F8",
        "ink": "#273342", "spine": "#505C6B", "sub": "#616D7C", "grid": "#EEF2F6", "zero_line": "#7F8A96",
    },
    "mono_focus": {
        "navy": "#4A739C", "navy_tint": "#C8D5E3", "navy_light": "#EEF3F8",
        "teal": "#6C7580", "teal_tint": "#D6DBE0", "teal_light": "#F1F3F5",
        "ochre": "#9EA5AE", "ochre_light": "#F2F4F6",
        "crimson": "#A66565", "crimson_tint": "#DFCACA", "crimson_light": "#F6F0F0",
        "purple": "#858C96", "purple_light": "#F2F3F5",
        "slate": "#B2B8C0", "slate_light": "#F2F4F6",
        "gray": "#CFD4DA", "gray_mid": "#9BA2AB", "gray_dark": "#5A626C", "gray_light": "#F4F5F7",
        "ink": "#20262E", "spine": "#4B525B", "sub": "#5E6670", "grid": "#EEF0F2", "zero_line": "#7A818A",
    },
    "lancet_botanical": {
        "navy": "#44736A", "navy_tint": "#C3D7D3", "navy_light": "#EDF4F2",
        "teal": "#7D9B84", "teal_tint": "#D8E3DA", "teal_light": "#F1F5F2",
        "ochre": "#CFB088", "ochre_light": "#F7F2EB",
        "crimson": "#C47D63", "crimson_tint": "#E8CCC1", "crimson_light": "#F7F0ED",
        "purple": "#8597A8", "purple_light": "#EFF3F6",
        "slate": "#A5B5B0", "slate_light": "#F0F4F2",
        "gray": "#C6CBC8", "gray_mid": "#959D99", "gray_dark": "#5D6661", "gray_light": "#F2F4F3",
        "ink": "#22302B", "spine": "#495852", "sub": "#5C6B65", "grid": "#ECF0EE", "zero_line": "#788680",
    },
    "cell_terracotta": {
        "navy": "#A86454", "navy_tint": "#E3CEC8", "navy_light": "#F7F1EF",
        "teal": "#6B838E", "teal_tint": "#D3DCE0", "teal_light": "#F0F3F5",
        "ochre": "#CBB38E", "ochre_light": "#F7F3EC",
        "crimson": "#8E4A52", "crimson_tint": "#DCC5C8", "crimson_light": "#F5EEF0",
        "purple": "#8B7D8C", "purple_light": "#F2F0F3",
        "slate": "#A6AFB4", "slate_light": "#F2F3F4",
        "gray": "#CBC8C4", "gray_mid": "#9B9691", "gray_dark": "#615D58", "gray_light": "#F4F3F1",
        "ink": "#2B2523", "spine": "#544D4A", "sub": "#69615D", "grid": "#F1EFEC", "zero_line": "#837B77",
    },
    "nejm_burgundy": {
        "navy": "#8F4F5A", "navy_tint": "#DECBD0", "navy_light": "#F6F0F2",
        "teal": "#4B6380", "teal_tint": "#C9D2DC", "teal_light": "#EEF1F5",
        "ochre": "#BFA274", "ochre_light": "#F6F1E8",
        "crimson": "#B36459", "crimson_tint": "#E4C7C3", "crimson_light": "#F7EFEF",
        "purple": "#7C6A82", "purple_light": "#F1EFF3",
        "slate": "#A3A9B2", "slate_light": "#F1F2F4",
        "gray": "#C8C8CC", "gray_mid": "#96969C", "gray_dark": "#5B5B63", "gray_light": "#F3F3F5",
        "ink": "#262328", "spine": "#4E4B52", "sub": "#646069", "grid": "#EFEFF2", "zero_line": "#7E7A84",
    },
    "morandi_oat": {
        "navy": "#8A715D", "navy_tint": "#DDD4CC", "navy_light": "#F6F3F0",
        "teal": "#6E8799", "teal_tint": "#D4DEE5", "teal_light": "#F0F4F7",
        "ochre": "#CDBBA5", "ochre_light": "#F8F5F0",
        "crimson": "#B37470", "crimson_tint": "#E5CECD", "crimson_light": "#F7F0F0",
        "purple": "#938896", "purple_light": "#F3F1F4",
        "slate": "#A8AEB2", "slate_light": "#F2F3F4",
        "gray": "#CFCBC6", "gray_mid": "#9F9A93", "gray_dark": "#65605A", "gray_light": "#F5F3F1",
        "ink": "#2E2925", "spine": "#57514C", "sub": "#6D6660", "grid": "#F2F0EC", "zero_line": "#878079",
    },
    "plum_sage": {
        "navy": "#725F82", "navy_tint": "#D7D0DF", "navy_light": "#F3F1F6",
        "teal": "#6E9484", "teal_tint": "#D5E2DC", "teal_light": "#F0F5F3",
        "ochre": "#CEB896", "ochre_light": "#F8F4ED",
        "crimson": "#B06B74", "crimson_tint": "#E3C8CC", "crimson_light": "#F7F0F1",
        "purple": "#8E7CA0", "purple_light": "#F3F0F6",
        "slate": "#A8A9B5", "slate_light": "#F1F2F5",
        "gray": "#CBCACF", "gray_mid": "#9998A0", "gray_dark": "#5F5E66", "gray_light": "#F4F3F5",
        "ink": "#26232B", "spine": "#4E4B55", "sub": "#64606B", "grid": "#F0EFF2", "zero_line": "#7E7B86",
    },
    "okabe_muted": {
        "navy": "#4E84AD", "navy_tint": "#C8DAE8", "navy_light": "#EEF4F9",
        "teal": "#C89256", "teal_tint": "#ECDBC5", "teal_light": "#F9F4EC",
        "ochre": "#589686", "ochre_light": "#EEF5F3",
        "crimson": "#BE715B", "crimson_tint": "#E8CBC2", "crimson_light": "#F8F0ED",
        "purple": "#A67E96", "purple_light": "#F5EFF3",
        "slate": "#9FB1BF", "slate_light": "#EFF3F6",
        "gray": "#C6CBD0", "gray_mid": "#949BA2", "gray_dark": "#5B6269", "gray_light": "#F3F5F6",
        "ink": "#222B33", "spine": "#4B545D", "sub": "#606972", "grid": "#EEF1F4", "zero_line": "#7A838C",
    },
    "nordic_ink": {
        "navy": "#B37E52", "navy_tint": "#E8D7C8", "navy_light": "#F8F3EE",
        "teal": "#636260", "teal_tint": "#D6D4D0", "teal_light": "#F3F2F0",
        "ochre": "#B8B2A9", "ochre_light": "#F4F3F1",
        "crimson": "#9E5C56", "crimson_tint": "#DEC7C5", "crimson_light": "#F6EFEF",
        "purple": "#85817C", "purple_light": "#F3F2F0",
        "slate": "#B2AEA8", "slate_light": "#F4F3F1",
        "gray": "#D1CDC7", "gray_mid": "#9E9992", "gray_dark": "#5D5954", "gray_light": "#F5F4F2",
        "ink": "#242220", "spine": "#504D49", "sub": "#65615C", "grid": "#F0EEEB", "zero_line": "#7F7A74",
    },
    "npg_classic": {
        "navy": "#3C5488", "navy_tint": "#BFC9DE", "navy_light": "#ECF0F7",
        "teal": "#00A087", "teal_tint": "#B3E3DB", "teal_light": "#E8F7F4",
        "ochre": "#F39B7F", "ochre_light": "#FDF0EC",
        "crimson": "#E64B35", "crimson_tint": "#F8C8C1", "crimson_light": "#FDEEEB",
        "purple": "#8491B4", "purple_light": "#EFF1F7",
        "slate": "#4DBBD5", "slate_light": "#E8F6FA",
        "gray": "#C8CED4", "gray_mid": "#929BA3", "gray_dark": "#565E66", "gray_light": "#F2F4F6",
        "ink": "#1D242B", "spine": "#475059", "sub": "#5C6670", "grid": "#ECEFF2", "zero_line": "#7A848E",
    },
    "aaas_classic": {
        "navy": "#3B4992", "navy_tint": "#BFC5E2", "navy_light": "#ECEEF8",
        "teal": "#008B45", "teal_tint": "#B4DFCA", "teal_light": "#E9F6EF",
        "ochre": "#E69F00", "ochre_light": "#FCF3DF",
        "crimson": "#BB0021", "crimson_tint": "#EEB8C1", "crimson_light": "#FBECEF",
        "purple": "#631879", "purple_light": "#F2E9F5",
        "slate": "#008280", "slate_light": "#E7F4F4",
        "gray": "#C8CCD1", "gray_mid": "#91969E", "gray_dark": "#545961", "gray_light": "#F2F3F5",
        "ink": "#1B2028", "spine": "#464C56", "sub": "#5B626D", "grid": "#ECEEF1", "zero_line": "#79808A",
    },
    "lancet_classic": {
        "navy": "#00468B", "navy_tint": "#B3C9DF", "navy_light": "#E8F0F8",
        "teal": "#0099B4", "teal_tint": "#B3E1EA", "teal_light": "#E8F6F9",
        "ochre": "#42B540", "ochre_light": "#ECF8EC",
        "crimson": "#D91E2A", "crimson_tint": "#F4BDC0", "crimson_light": "#FDECEF",
        "purple": "#925E9F", "purple_light": "#F4EEF6",
        "slate": "#FDAF91", "slate_light": "#FEF3EE",
        "gray": "#C7CCD1", "gray_mid": "#90979F", "gray_dark": "#535A62", "gray_light": "#F2F4F6",
        "ink": "#1B222A", "spine": "#454D57", "sub": "#5B636E", "grid": "#ECEFF2", "zero_line": "#78808A",
    },
    "nejm_classic": {
        "navy": "#0072B5", "navy_tint": "#B3D6EB", "navy_light": "#E8F3FA",
        "teal": "#20854E", "teal_tint": "#B9DEC9", "teal_light": "#EAF5EF",
        "ochre": "#E18727", "ochre_light": "#FBF1E4",
        "crimson": "#BC3C29", "crimson_tint": "#ECC2BC", "crimson_light": "#FAEDEB",
        "purple": "#7876B1", "purple_light": "#F0F0F7",
        "slate": "#6F99AD", "slate_light": "#EEF3F6",
        "gray": "#C8CDD1", "gray_mid": "#92989F", "gray_dark": "#555C63", "gray_light": "#F3F4F6",
        "ink": "#1C232A", "spine": "#474F57", "sub": "#5C656E", "grid": "#ECEFF2", "zero_line": "#78828B",
    },
    "nmi_vibrant": {
        "navy": "#1F78B4", "navy_tint": "#B9D7EC", "navy_light": "#E9F3FA",
        "teal": "#00A2D8", "teal_tint": "#B5E4F4", "teal_light": "#E7F6FC",
        "ochre": "#7F8C8D", "ochre_light": "#F0F2F2",
        "crimson": "#B8293D", "crimson_tint": "#EBC0C6", "crimson_light": "#FAEBEE",
        "purple": "#5C6B73", "purple_light": "#EEF1F2",
        "slate": "#8E9AA0", "slate_light": "#F1F3F4",
        "gray": "#CACFD4", "gray_mid": "#8D959E", "gray_dark": "#4B525A", "gray_light": "#F3F4F6",
        "ink": "#1A2026", "spine": "#454D56", "sub": "#5C656F", "grid": "#ECEFF2", "zero_line": "#78828C",
    },
    "ieee_okabe": {
        "navy": "#0072B2", "navy_tint": "#B3D6EA", "navy_light": "#E8F3F9",
        "teal": "#E69F00", "teal_tint": "#F8E1AC", "teal_light": "#FDF6E6",
        "ochre": "#009E73", "ochre_light": "#E7F6F1",
        "crimson": "#D55E00", "crimson_tint": "#F4CCB0", "crimson_light": "#FCF0E7",
        "purple": "#CC79A7", "purple_light": "#F9EFF4",
        "slate": "#56B4E9", "slate_light": "#EBF6FC",
        "gray": "#C8CDD2", "gray_mid": "#9299A0", "gray_dark": "#565D64", "gray_light": "#F3F4F6",
        "ink": "#1B2229", "spine": "#464F57", "sub": "#5D666F", "grid": "#ECEFF2", "zero_line": "#7A838C",
    },
    "jama_bold": {
        "navy": "#006B8F", "navy_tint": "#B2D4DF", "navy_light": "#E8F2F6",
        "teal": "#DF8F44", "teal_tint": "#F6DDC4", "teal_light": "#FCF4EB",
        "ochre": "#00A170", "ochre_light": "#E7F6F1",
        "crimson": "#D24B4B", "crimson_tint": "#F2C7C7", "crimson_light": "#FBEFEF",
        "purple": "#6A6599", "purple_light": "#EFEFF5",
        "slate": "#79AF97", "slate_light": "#EFF5F2",
        "gray": "#C7CCD0", "gray_mid": "#91979D", "gray_dark": "#545A61", "gray_light": "#F2F4F5",
        "ink": "#1C2328", "spine": "#474F55", "sub": "#5D666D", "grid": "#ECEFF1", "zero_line": "#788188",
    },
}

_ENV_THEME = (os.environ.get("SCI_FIG_THEME") or os.environ.get("FOD_FIG_THEME") or "classic_opaque").strip()
ACTIVE_THEME: str = _ENV_THEME if _ENV_THEME in THEMES else "classic_opaque"
PALETTE: dict[str, str] = dict(THEMES[ACTIVE_THEME])


def list_themes(group: str | None = None) -> list[str]:
    """Return names of registered publication palette themes (optionally filtered by group)."""
    if group is None:
        return list(THEMES.keys())
    return [k for k in THEMES if THEME_META[k]["group"] == group]


def get_registered_hex_colors() -> set[str]:
    """Return uppercase #RRGGBB set of all colors belonging to registered THEMES."""
    return {hx.upper() for pal in THEMES.values() for hx in pal.values()}


def get_theme_name() -> str:
    """Return the currently active palette theme name."""
    return ACTIVE_THEME


@dataclass(frozen=True)
class MethodStyle:
    key: str
    color: str
    light_color: str
    linestyle: str
    marker: str
    label_zh: str
    label_en: str
    zorder: int = 3

    def label(self, lang: str = "en") -> str:
        return self.label_zh if lang == "zh" else self.label_en


METHOD_STYLES: dict[str, MethodStyle] = {}
_CUSTOM_STYLE_SPECS: dict[str, tuple[str, str, str, str, str, str, int]] = {}


def _rebuild_method_styles() -> None:
    METHOD_STYLES.clear()
    METHOD_STYLES.update({
        "ours": MethodStyle("ours", PALETTE["navy"], PALETTE["navy_light"], "-", "o", "本文方法 (Ours)", "Ours", 6),
        "ours_clean": MethodStyle("ours_clean", PALETTE["navy_tint"], PALETTE["navy_light"], "--", "s", "主干基线", "Backbone (Base)", 4),
        "variant": MethodStyle("variant", PALETTE["teal"], PALETTE["teal_light"], "-", "D", "增强变体", "Variant (+Mod)", 5),
        "variant_clean": MethodStyle("variant_clean", PALETTE["teal_tint"], PALETTE["teal_light"], "--", "^", "变体基线", "Variant (Base)", 3),
        "ablation": MethodStyle("ablation", PALETTE["crimson"], PALETTE["crimson_light"], "-.", "v", "关键模块消融", "w/o Core Module", 4),
        "baseline_1": MethodStyle("baseline_1", PALETTE["gray_dark"], PALETTE["gray_light"], "--", "s", "对比方法 1", "Baseline 1", 3),
        "baseline_2": MethodStyle("baseline_2", PALETTE["gray_mid"], PALETTE["gray_light"], "-.", "^", "对比方法 2", "Baseline 2", 3),
        "baseline_3": MethodStyle("baseline_3", PALETTE["slate"], PALETTE["slate_light"], ":", "P", "对比方法 3", "Baseline 3", 2),
        "baseline_4": MethodStyle("baseline_4", PALETTE["gray"], PALETTE["gray_light"], ":", "X", "对比方法 4", "Baseline 4", 2),
    })
    for key, (color_slot, light_slot, ls, mk, l_zh, l_en, zo) in _CUSTOM_STYLE_SPECS.items():
        METHOD_STYLES[key] = MethodStyle(
            key=key,
            color=PALETTE.get(color_slot, color_slot),
            light_color=PALETTE.get(light_slot, light_slot),
            linestyle=ls,
            marker=mk,
            label_zh=l_zh,
            label_en=l_en,
            zorder=zo,
        )


def register_method_style(
    key: str,
    *,
    color_slot: str = "navy",
    light_slot: str = "navy_light",
    linestyle: str = "-",
    marker: str = "o",
    label_zh: str = "",
    label_en: str = "",
    zorder: int = 4,
) -> MethodStyle:
    """Register a project-specific semantic style bound to PALETTE slot names (survives set_theme)."""
    _CUSTOM_STYLE_SPECS[key] = (
        color_slot,
        light_slot,
        linestyle,
        marker,
        label_zh or key,
        label_en or key,
        zorder,
    )
    _rebuild_method_styles()
    return METHOD_STYLES[key]


def set_theme(name: str) -> dict[str, str]:
    """Switch the active palette theme globally (in-place update of PALETTE, METHOD_STYLES & SVG PASTEL)."""
    global ACTIVE_THEME
    if name not in THEMES:
        valid = ", ".join(THEMES)
        raise KeyError(f"Unknown palette theme '{name}'. Valid themes: {valid}")
    ACTIVE_THEME = name
    PALETTE.clear()
    PALETTE.update(THEMES[name])
    _rebuild_method_styles()
    prim_mod = sys.modules.get("sci_fig.primitives")
    if prim_mod is not None and hasattr(prim_mod, "sync_pastel_from_palette"):
        prim_mod.sync_pastel_from_palette(PALETTE)
    return PALETTE


_rebuild_method_styles()


def get_method_style(key: str) -> MethodStyle:
    if key not in METHOD_STYLES:
        valid = ", ".join(sorted(METHOD_STYLES))
        raise KeyError(f"Unknown method style '{key}'. Valid keys: {valid}")
    return METHOD_STYLES[key]


def get_factorial_styles() -> tuple[MethodStyle, MethodStyle, MethodStyle, MethodStyle]:
    """Return 2x2 factorial styles (2 hues x 2 lightness steps: base_a, full_a, base_b, full_b)."""
    return (
        METHOD_STYLES["ours_clean"],
        METHOD_STYLES["ours"],
        METHOD_STYLES["variant_clean"],
        METHOD_STYLES["variant"],
    )


def get_focus_style(is_ours: bool, baseline_index: int = 0) -> dict[str, object]:
    """Crisp slim Focus-and-Grayscale curve style (TPAMI / NeurIPS YOLOv10 linework)."""
    if is_ours:
        return {
            "color": PALETTE["navy"],
            "linestyle": "-",
            "linewidth": 1.18,
            "marker": "o",
            "markersize": 3.5,
            "markeredgecolor": "#FFFFFF",
            "markeredgewidth": 0.30,
            "alpha": 1.0,
            "zorder": 6,
        }
    baseline_cycle = (
        (PALETTE["gray_dark"], "--", "s"),
        (PALETTE["gray_mid"], "-.", "^"),
        (PALETTE["crimson"], ":", "v"),
        (PALETTE["slate"], "--", "D"),
        (PALETTE["gray"], "-.", "P"),
    )
    color, ls, mk = baseline_cycle[baseline_index % len(baseline_cycle)]
    return {
        "color": color,
        "linestyle": ls,
        "linewidth": 0.85,
        "marker": mk,
        "markersize": 2.8,
        "markeredgecolor": "#FFFFFF",
        "markeredgewidth": 0.25,
        "alpha": 0.92,
        "zorder": 3,
    }
