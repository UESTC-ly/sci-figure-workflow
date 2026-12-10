# 顶刊 / 顶会科研配图视觉标杆参考库（`references/`）

本目录共收录 **27 幅**公开发表（CC BY 4.0 / arXiv Open Access）的真实顶刊与顶会配图原件——涵盖 **综合与机器智能顶刊（*Nature*、*Nature Machine Intelligence*，5 幅，01–05）** 与 **计算机视觉与神经网络顶级期刊及会议（*IEEE TPAMI*、*IJCV*、*ICCV*、*CVPR*、*NeurIPS*、*ICML*、*ICRA*，22 幅，06–27）**，作为 AI Agent 绘制学术论文配图（神经网络架构、跨模态融合、结构重参数化、渐进消融、多类别热图、速度-精度帕累托前沿与统计检验）的直接视觉标杆。

- **首选风格详细多维规范（纯白底 · 实色黑框 · 出版衬线体系）**：[STYLE_PROFILE_CLASSIC_OPAQUE.md](STYLE_PROFILE_CLASSIC_OPAQUE.md)
- **首选风格 12 幅核心锚点一页画廊**：[classic_opaque_style_gallery.png](classic_opaque_style_gallery.png)
- **计算机与神经网络 22 幅精选一页画廊**：[cs_nn_references_gallery.png](cs_nn_references_gallery.png)
- **21 套内置配色方案全景效果总览海报**：[palette_themes_showcase.png](palette_themes_showcase.png)

> **参考库筛选说明**：已剔除原有含半透明粉彩泳道大底框与柔和同色描边的旧版 `09`/`10`（*IJCV* 2025 LiDAR-3D），并按三大黄金锚点（`07 YOLOv10`、`08 InternImage`、`11 RobustDet`）增补 9 幅经逐张目检筛选的纯白底实色黑框原件（新 `09`、`10` 与 `21–27`）。

---

## 一、 收录图件清单与核心借鉴点（共 27 幅）

### 1. 综合与机器智能顶刊（*Nature* / *Nature Machine Intelligence*，01–05）

| 文件 | 期刊 / 年份 | 论文与 DOI | 许可 | 核心设计范式 |
| :--- | :--- | :--- | :---: | :--- |
| [01_nature2024_provgigapath_fig1_arch.png](01_nature2024_provgigapath_fig1_arch.png) | *Nature* (2024) | Xu et al., *Prov-GigaPath*, `10.1038/s41586-024-07441-w` | CC BY 4.0 | 宏—微架构联排（虚线局部放大）；全图仅 2–3 种极浅粉彩配细黑线，无高饱和色块与顶部横幅 |
| [02_nature2024_provgigapath_fig2_bars.png](02_nature2024_provgigapath_fig2_bars.png) | *Nature* (2024) | 同上（Fig. 2） | CC BY 4.0 | **无黑框柱状图（Borderless Bars）** + **低饱和邻近明度梯度**（仅 Ours 深靛灰，其余基线极淡雾紫/藕荷/浅米沙） |
| [03_nmi2024_cancerfm_fig2_focus_gray.png](03_nmi2024_cancerfm_fig2_focus_gray.png) | *Nature Machine Intelligence* (2024) | Pai et al., `10.1038/s42256-024-00807-9` | CC BY 4.0 | **Focus + Grayscale 典范**：7 方法对比仅 Ours 用 1 种主蓝，其余基线全用中性灰阶+细斜纹；消融仅用单色 5 阶渐变 |
| [04_nmi2024_cancerfm_fig4_minimal_2color.png](04_nmi2024_cancerfm_fig4_minimal_2color.png) | *Nature Machine Intelligence* (2024) | 同上（Fig. 4） | CC BY 4.0 | **极限双色克制**：全图 5 面板（柱图/散点/箱线）只用 1 种主蓝 + 1 种中性灰，柱体无黑框、脊线极细 |
| [05_nmi2025_raddino_fig1_multipanel.png](05_nmi2025_raddino_fig1_multipanel.png) | *Nature Machine Intelligence* (2025) | Pérez-García et al., *RAD-DINO*, `10.1038/s42256-024-00965-w` | CC BY 4.0 | 多面板信息整合：上排任务流程、下排无黑框多组柱图，基线极淡粉棕/灰紫，仅 Ours 落在主蓝 |

### 2. 计算机视觉与神经网络顶刊 / 顶会（*IEEE TPAMI* / *IJCV* / *ICCV* / *CVPR* / *NeurIPS* / *ICML* / *ICRA*，06–27）

> 标 **`[首选锚点]`** / **`[同宗优选]`** 的 12 幅原件共同定义本库首选 **Classic Opaque Serif Academic** 架构图风格（见 [classic_opaque_style_gallery.png](classic_opaque_style_gallery.png) 与 [STYLE_PROFILE_CLASSIC_OPAQUE.md](STYLE_PROFILE_CLASSIC_OPAQUE.md)）。

| 文件 | 期刊 / 会议 | 论文与 DOI / arXiv | 图件类型 | 核心设计范式 |
| :--- | :--- | :--- | :---: | :--- |
| [06_neurips2024_yolov10_fig2_arch_bar.png](06_neurips2024_yolov10_fig2_arch_bar.png) | *NeurIPS* (2024) | Wang et al., *YOLOv10*, `arXiv:2405.14458` | 检测架构 + 柱图 | 梯形骨干 + 黑框清晰模块 + 双色无黑框柱图对照，无顶部/底部说明条 |
| [07_neurips2024_yolov10_fig3_micro_blocks.png](07_neurips2024_yolov10_fig3_micro_blocks.png) | *NeurIPS* (2024) | 同上（Fig. 3） | **模块微结构 `[首选锚点]`** | 纯白底 + 竖虚线分栏 + 实色浅蓝/浅杏/奶油黄/淡紫锐边块 + 黑白圆圈算子（`⊕`/`C`）+ 白内底虚线重复框 + 底部居中 `(a)(b)(c)` `Times New Roman` |
| [08_tpami2023_internimage_stage_arch.png](08_tpami2023_internimage_stage_arch.png) | *IEEE TPAMI* / *CVPR* | Wang et al., *InternImage*, `arXiv:2211.05778` | **单栏分层骨干 `[首选锚点]`** | **单点深红创新高亮**：纯黑锐边 + 左侧花括号标 `H/4→H/32` 斜体维度，其余算子浅灰/奶油黄退后，仅核心 `DCNv3` 用浅绯红底 + 深红粗框与红箭头突出，右下附纯白黑框 `stacking rules` 公式盒 |
| [09_icra2023_bevfusion_dualstream_arch.png](09_icra2023_bevfusion_dualstream_arch.png) | *ICRA* (2023) | Liu et al., *BEVFusion*, `arXiv:2205.13542` | **2D/3D 双流融合 `[同宗优选]`** | **零果冻底框双流范式**（替代旧版半透明泳道图）：纯白画布自然留白分轨，左端真实多视角 RGB + LiDAR 点云 → 上下琥珀/天蓝分支汇聚至双色 BEV 张量 → 右端纯黑框真实 BEV 分割与 3D 检测输出闭环，纯黑箭头 + `Times New Roman` |
| [10_cvpr2024_repvit_block_reparam.png](10_cvpr2024_repvit_block_reparam.png) | *CVPR* (2024) | Wang et al., *RepViT*, `arXiv:2307.09283` | **单栏紧凑子模块 `[同宗优选]`** | 与 `07 YOLOv10` 同团队同色系：纯白底 + 粗黑竖虚线分栏 + 实心冰蓝 `1×1` / 浅杏 `3×3 DW` / 中灰 `SE` + 锐利深色边框 + 空心宽箭头 `Inference ⟹` 表达推理重参数化折叠 + 底部 `(a)(b)` `Times New Roman` |
| [11_ijcv2025_robustdet_roi_memory_arch.png](11_ijcv2025_robustdet_roi_memory_arch.png) | *IJCV* (2025) | *Robust Object Detection with Continual TTA*, `10.1007/s11263-025-02465-9` | **宏观系统与 RoI 框架 `[首选锚点]`** | **纯白底高反差实色主块白字**（深蓝骨干梯形、焦橙核心检测器、橄榄绿/钢蓝支路）+ **平滑三面平涂 3D `RoI Features` 立方体** + 白色红字垂直梯形 + 底部白底黑虚线图例胶囊区分红/黑双色箭头 |
| [12_neurips2024_vmamba_arch_ablation_roadmap.png](12_neurips2024_vmamba_arch_ablation_roadmap.png) | *NeurIPS* (2024) | Liu et al., *VMamba*, `arXiv:2401.10166` | **模块演进 + 渐进消融表图** | 左半 `(b)⇒(c)⇒(d)` 展示模块三步改进脉络（红虚线框标出删减分支）；右半 `(e)` **ConvNeXt 式路线图消融**：水平紫靛渐变条叠加 `GFLOPs` 与 `Throughput` 轨迹 |
| [13_neurips2024_vmamba_ss2d_scan_mechanism.png](13_neurips2024_vmamba_ss2d_scan_mechanism.png) | *NeurIPS* (2024) | 同上（SS2D 机制） | 空间数据流 + 方程 | **实景切片与数学公式同框法**：左/右用带编号 `1..9` 的真实图像块展示四向扫描与合并，中央直接嵌入暖色圆角状态空间方程框 |
| [14_icml2024_vim_encoder_macro_micro.png](14_icml2024_vim_encoder_macro_micro.png) | *ICML* (2024) | Zhu et al., *Vision Mamba (Vim)*, `arXiv:2401.09417` | **实景嵌图编码器宏—微** | 左下直接嵌入**真实输入图片与切分后的 Patch Token 图像条带**；右半 `L×` 容器内用**浅米橙 vs 浅冰蓝**对称区分前/后向 `Conv1d + SSM`，配紫色梯形线性层与 `⊗/⊕` 算子 |
| [15_icml2024_vim_scaling_speed_memory.png](15_icml2024_vim_scaling_speed_memory.png) | *ICML* (2024) | 同上（Teaser） | **多任务 + 算力显存扩展** | 全图仅 **钢蓝 vs 藕紫双色**：左 2×2 无框小柱图对比四任务精度，中/右折线随分辨率扩展，**直接在尾端画垂直双箭头标注 `2.8× faster` 与 `-86.8% memory` / `OOM`** |
| [16_cvpr2024_yoloworld_openvocab_det.png](16_cvpr2024_yoloworld_openvocab_det.png) | *CVPR* (2024) | Cheng et al., *YOLO-World*, `arXiv:2401.17270` | **开放集目标检测** | 真实输入图片 + 多尺度 3D 倾斜特征平面堆叠 + 纵向贯穿的 `Vision-Language PAN` 融合柱 + 右上 `Region-Text Matching` 对应矩阵 |
| [17_cvpr2025_mambavision_multistage_backbone.png](17_cvpr2025_mambavision_multistage_backbone.png) | *CVPR* (2025) | Hatamizadeh & Kautz (NVIDIA), *MambaVision*, `arXiv:2407.08083` | **实景输入 + 比例多阶段骨干** | 左侧嵌入真实高分辨率样本图，Stage 1→4 模块**物理高度随 `H/4 → H/8 → H/16 → H/32` 逐级递减**，衔接暖杏色下采样梯形与鼠尾草绿算子块 |
| [18_cvpr2025_overlock_context_arch.png](18_cvpr2025_overlock_context_arch.png) | *CVPR* (2025) | Lou et al., *OverLoCK*, `arXiv:2502.20087` | 多子网协同架构 | 极淡粉彩虚线框划分三子网，绿立方体表示三维上下文先验，右侧独立列出 `Feature Flow`（黑）与 `Context Guidance Flow`（红）双箭头图例 |
| [19_cvpr2025_overlock_dynamic_kernel_micro.png](19_cvpr2025_overlock_dynamic_kernel_micro.png) | *CVPR* (2025) | 同上（动态核微结构） | **算子级精细解剖** | 透明 3D 立方体内嵌薄荷绿子张量 + 显式标注每步维度（`G×C/G×K×K`）+ 青色亲和矩阵网格 + 右侧真实图像 `3×3` 采样直觉图 |
| [20_cvpr2025_overlock_pareto_tradeoff.png](20_cvpr2025_overlock_pareto_tradeoff.png) | *CVPR* (2025) | 同上（四象限基准） | **速度-精度帕累托** | 顶会经典 `FLOPs / Throughput vs Accuracy` 四联图：**仅本文方法用醒目红色粗实线 + 五角星包络在最左上角，十余种对比模型全部退为细虚线** |
| [21_iccv2021_swin_macro_micro_arch.png](21_iccv2021_swin_macro_micro_arch.png) | *ICCV* (2021, Best Paper) | Liu et al., *Swin Transformer*, `arXiv:2103.14030` | **宏—微联排骨干 `[同宗优选]`** | 纯白画布 + **白内底粗黑虚线 `Stage 1–4` 容器（零半透明填色）** + 顶部斜体分式维度 + 竖虚线右侧展开两级块（淡绿 `LN` / 淡紫 `W-MSA` / 冰蓝 `MLP` + 纯黑描边与 `⊕`） |
| [22_cvpr2021_repvgg_structural_reparam.png](22_cvpr2021_repvgg_structural_reparam.png) | *CVPR* (2021) | Ding et al., *RepVGG*, `arXiv:2101.03697` | **结构重参数化 `[同宗优选]`** | 与 `08 InternImage` 同系：纯白底 + 竖虚线对照 `(A) 结构视角` 与 `(B) 参数视角`，尖角实色块配纯黑边框、斜线填充 BN 条、花括号分组、核参数网格与底部黑框单行图例，100% `Times New Roman` |
| [23_cvpr2022_replknet_brace_hierarchy.png](23_cvpr2022_replknet_brace_hierarchy.png) | *CVPR* (2022) | Ding et al., *RepLKNet*, `arXiv:2203.06717` | **极限双色层级展开 `[同宗优选]`** | 纯白底、仅用**淡绿 + 冰蓝**两色尖角黑框矩形 + 三级黑色花括号 `{` 从 `Stem/Stage` 逐级展开至残差微算子，100% `Times New Roman` |
| [24_cvpr2024_unireplknet_3level_arch.png](24_cvpr2024_unireplknet_3level_arch.png) | *CVPR* (2024) | Ding et al., *UniRepLKNet* (Fig. 1), `arXiv:2311.15599` | **单点高亮三级展开 `[同宗优选]`** | `InternImage` 同系演进：三级黑色花括号展开，中列仅核心 `LarK Block` 用实心暖橙高亮（`SmaK` 退为冰蓝），右侧展开沙漏梯形 `SE Block` 与 `FFN`，100% `Times New Roman` |
| [25_cvpr2024_unireplknet_dilated_reparam.png](25_cvpr2024_unireplknet_dilated_reparam.png) | *CVPR* (2024) | 同上（Fig. 2） | **横虚线等效核折叠 `[同宗优选]`** | 水平黑虚线分隔 `Structure / Parameter Perspective` 双视角，纯白黑框多分支卷积对齐下方空洞核权重热格，实色块箭头 `Re-parameterize` 一目了然，100% `Times New Roman` |
| [26_cvpr2024_repvit_macro_transitions.png](26_cvpr2024_repvit_macro_transitions.png) | *CVPR* (2024) | Wang et al., *RepViT* (Fig. 3), `arXiv:2307.09283` | **演化对照 + 维度上墙 `[同宗优选]`** | 与 `07 YOLOv10` 同团队：两条粗黑竖虚线切分 `(a)⇒(b) \| (c)⇒(d) \| (e)⇒(f)` 三组结构对比，每根箭头旁以标准斜体分式标全 `B × C × H/s × W/s`，100% `Times New Roman` |
| [27_cvpr2022_transfusion_crossmodal_blocks.png](27_cvpr2022_transfusion_crossmodal_blocks.png) | *CVPR* (2022) | Bai et al., *TransFusion* (Detailed), `arXiv:2203.11496` | **跨模态双解码块 `[同宗优选]`** | 纯白底 + 白内底粗黑虚线 `×N` 框 + 直棱实色纯黑框算子（仅跨模态核心 `Spatial Modulated Attention` 用暖橙高亮）+ 底部彩色分段 Query Token 条（注：借鉴其零果冻黑框结构，字形仍按本库规范锁定 `Times New Roman` + 宋体） |

---

## 二、 提炼出的 10 条硬性设计准则（详见 [STYLE_PROFILE_CLASSIC_OPAQUE.md](STYLE_PROFILE_CLASSIC_OPAQUE.md)）

0. **首选纯白底 · 实色黑框 · 统一出版衬线体系（架构 / 机理图铁律）**
   - 严禁半透明/淡彩"果冻色"大背景泳道框、模糊投影、荧光外发光与线性渐变；画布锁定 **纯白 `#FFFFFF`**，分区只用留白、黑/深灰虚线分隔线、**白内底**虚线重复框或黑色花括号 `{`。
   - 宏观框架（图 09、11）采用**实色深底白字主块**（深蓝 `#1B4F7C` / 橄榄 `#4A7734` / 核心焦赭橙 `#BA5A24`）+ **三面平涂无棋盘格 3D 立方体** + 底部白底黑虚线图例胶囊；微观算子（图 07、08、10、21–27）采用**实色明快粉彩 + 纯黑描边** + **深红单点高亮**（`#F6C8C8` 底 / `#A62020` 粗框 / `#8B1A1A` 字）与纯白黑框规则盒。
   - **全篇零 UI 无衬线字体、零多字体混排、零 Unicode 假上下标**：SVG 与 Matplotlib 统一锁定 **`'Times New Roman', 'Songti SC', serif`**（`Times New Roman` 置顶于 `Songti SC` 之前），浅底文字与主线条用**纯黑 `#000000`**（禁用 Tailwind 蓝灰 `#1E293B`），深底主块用**纯白 `#FFFFFF`**，变量斜体、SVG 上下标统一 `<tspan baseline-shift>` 且 `≥ 4.82 pt`。

1. **颜色数量 ≤ 2 主色 + 中性灰阶，且单图必须拉开三层明暗反差**
   - 单因素/多基线对比（图 03、04、15、20）优先采用 **Focus + Grayscale**（仅本文方法用 1 种主色，基线退居灰阶或细虚线）；同时在单图内部调动“主焦点色 + 深炭灰/副色 + 警示色 + 极浅底带”，严禁全图只铺近似浅米/浅灰导致平淡发闷。
   - 2×2 因子实验采用 **“2 色相 × 浅/中双明度”**（`sci_fig.get_factorial_styles()`）。
2. **彻底取消柱体黑框 + 拒绝密集细柱叠白底散点**
   - 100% 柱体无黑色描边（`edgecolor="none"`）；≥ 8 根细柱只保留干净柱 + 细灰 `±1 SD` 误差棒，不叠杂乱白底圆点。
   - 双指标量纲悬殊（如 F1 90%+ 与 ECE 0–8%）时，**严禁双 y 轴折线硬压柱体**，改用**同轴上下分栏（Shared-X Stacked Subpanels）**。
3. **反“全篇柱状图惯性”——按数据结构路由多样顶刊图型**
   - 有序退化/参数梯度 → **误差带折线轨迹** 或 **二维相空间向量位移图（2D Vector Shift）**；
   - 双工作点/干预前后配对 → **坡度图（Slopegraph）** 或 **配对哑铃图（Dumbbell）**；
   - 消融增益/误差跨数量级 → **发散棒棒糖图（Diverging Δ-Lollipop）** 或 **对数棒棒糖图（Log Lollipop）**；
   - 多类别 × 多方法矩阵 → **注释热图（Annotated Heatmap）**；
   - 算力/吞吐/误报权衡 → **帕累托前沿包络曲线（Operating Envelope / Pareto Frontier）**。
4. **神经网络架构“单点创新高亮 + 几何比例编码 + 实景图像嵌入”**
   - 常规层用极浅灰/米白/雾蓝退居背景，**只把核心创新模块用主题主色/强调框点亮**；多尺度阶段按 `H/4 → H/32` 逐级缩小模块高度，衔接下采样梯形（`sci_fig.primitives.trapezoid_block`）。
   - **实景样本嵌入（图 13、14、17、19）**：在视觉与跨模态架构的输入端、Patch Token 切片序列、中间物理分支与输出预测端，通过 `sci_fig.primitives.embedded_image_box` 与 `patch_token_strip` 直接嵌入真实样本图与热图，避免全图纯空心文字方块。
5. **架构图复杂度自适应栏宽**
   - 3–6 个算子的简单独立子模块（图 10）一律用**单栏宽度**（`8.0–8.9 cm`）紧凑排布；复杂多尺度全网（图 01、09、14）用**通栏宽度**（`16.1–18.2 cm`）宏—微联排。
6. **跨模态双流"无底框分轨 + 显式红/黑双语义箭头图例"**（图 09、11、18）：靠纯白留白自然上下分隔不同模态（不铺半透明彩带），主特征流用纯黑实线箭头 `#000000`，关键可靠性门控/梯度/旁路流用深红实线箭头 `#A62020`，训练期分支用深灰虚线箭头 `#595959`，收进底部单个白底黑虚线图例胶囊。
7. **算子微结构“张量维度上墙 + 符号/方程同框”**（图 13、14、19）：连线旁显式标注形状（`C×H×W`），用 `⊕/⊗/⊙/C` 圆圈替代大段文字。
8. **效率与扩展曲线尾端直接标倍率双箭头**（图 15）：直接在末端画垂直双箭头标注 `2.8× faster` / `-86.8% memory`。
9. **画布零冗余说明文字**：严禁顶部/底部说明横幅、`注：`/`Note:` 脚注、表号交叉引用（`见表 X`）、SaaS 大圆角卡片（`rx >= 8`）、画布内总标题或来源声明。

---

## 三、 内置 21 套可一键切换的顶刊成套配色方案

- **21 套全景效果总览海报（每套含 9 色卡 + 5 类实图预览）**：[palette_themes_showcase.png](palette_themes_showcase.png)
- **A 组 7 套大图详解（冷色 / 经典低饱和工程系 × 6 类实图）**：[palette_themes_cool.png](palette_themes_cool.png)
- **B 组 7 套大图详解（绿调 / 暖调 / 紫调 / 色盲安全低饱和 × 6 类实图）**：[palette_themes_warm_bio.png](palette_themes_warm_bio.png)
- **C 组 7 套大图详解（经典顶刊明快 / 非低饱和原色 × 6 类实图）**：[palette_themes_vivid.png](palette_themes_vivid.png)

通过 `sci_fig.set_theme("<name>")` 或环境变量 `SCI_FIG_THEME=<name>` 一键全局换肤（矢量 SVG 粉彩填充亦自动同步）：

| 分组 | 7 套内置主题 (`theme`) |
| :--- | :--- |
| **A 组 · 冷色/工程低饱和** | `nmi_steel`（默认） · `nature_gigapath` · `science_slate` · `economist_cyan` · `nature_physics` · `cvpr_pastel` · `mono_focus` |
| **B 组 · 绿/暖/紫低饱和** | `lancet_botanical` · `cell_terracotta` · `nejm_burgundy` · `morandi_oat` · `plum_sage` · `okabe_muted` · `nordic_ink` |
| **C 组 · 经典顶刊明快原色** | `npg_classic` · `aaas_classic` · `lancet_classic` · `nejm_classic` · `nmi_vibrant` · `ieee_okabe` · `jama_bold` |
