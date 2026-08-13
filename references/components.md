# 页面设计与组件规范

本文件是 tta-ppt 的唯一设计规范。进入 `author_slides` 后完整读取一次；制作具体页面时按照当前构图家族选择相关部分。组件提供可靠几何和视觉语言，不规定页面字段或固定模板。

## 目录

1. 设计执行顺序
2. 视觉层级
3. 版式节奏
4. 构图家族
5. 字号与文字节奏
6. 布局和表面组件
7. 0.0.1 版式纪律
8. 0.0.2 笔记强调
9. 背景与局部装饰
10. 流程、关系和数据
11. 媒体与证据
12. 页面局部 CSS
13. 页面完成检查

## 设计执行顺序

每页按照以下顺序完成：

1. 写出观众需要看懂的唯一判断。
2. 判断内容关系，确定构图家族：聚焦、对照、顺序、主次、关系、证据或数据。
3. 选择最接近的 starter，先定视觉重心的位置和面积，再填内容。
4. 排纵向三段节奏：标题区、主关系区、可选收尾区。
5. 处理字号、间距和素材。
6. 最后添加一处网格、点纹理或几何装饰，位置跟随构图的空区。
7. 内容页点一处笔记强调：荧光笔、旁注、三线表或机制手绘。

渐进自由度固定为：

```text
starter → 组合组件 → 修改局部 DOM/CSS → 完全自定义页面
```

不要为了当前页修改其他页面。只有多页都需要的稳定能力才进入 runtime；单页表达留在自己的 `.s-<id>` 中。

## 视觉层级

每页只有三级，从强到弱：

- **判断层**：标题或页面唯一结论。最大字号，一页一处。标题写成观众能同意或反对的判断句，不用「市场分析」「项目背景」这类目录词。
- **关系层**：主构图本身——对照轴、轨道、媒体、图表或主表面。占页面最大面积。
- **支撑层**：注释、来源、图注和辅助说明。小一级字号，`--ink-2` 或 `--ink-3`。

层级规则：

- 一页一个视觉重心。主单元与次单元的面积差至少约 1.6:1；分不出主次的等权排列就是卡片墙。
- 层级靠字号阶梯、面积、色调和留白建立，不靠多层描边、嵌套面板或加粗堆叠。
- 默认一页最多一个主深色面、一个 accent 色调面。
- 第二层信息只有三个去处：合并为材料已经支持的共享说明；只展开一个当前重点；拆到下一页。共享说明不能自动生成材料中不存在的总结或行动建议。

重复单元的承载量随数量下降：

- 2 个并列单元：每个可以包含标题、一段解释和一个必要证据。
- 3 个并列单元：每个保留标题和一段解释；只有一个重点单元可以增加证据。
- 4 个及以上等宽单元：每个只保留编号或时间、标题和一句短解释。
- 5–8 个步骤：只有标题级信息时可以使用两行路线；需要逐步解释时拆成“总览页 + 重点页”。

## 版式节奏

### 纵向三段

标题之后的主要关系占安全区约 55%–70% 高度，视觉重心接近页面中部：

- **标题区**：`.tta-head`（label + 标题 + 可选引导段），紧凑，约占安全区 12%–20%。
- **主关系区**：`.tta-main-fill`，内容在区域内默认垂直居中；只有时间线、长清单或明确从上向下阅读的内容顶端对齐。
- **收尾区**（可选）：hairline 分隔后的一到两行共享说明，只出现一次。

```html
<div class="frame tta-stack">
  <header class="tta-head">…</header>
  <main class="tta-main-fill">…</main>
</div>
```

```css
.s-page .frame {
  position: absolute;
  inset: 0;
}
```

`.tta-main-fill` 提供 `flex:1; min-height:0`。不要用一组固定 `top` 坐标把内容钉在页面上方。如果主要内容在页面约 60% 高度之前结束、页脚却贴在最底部，先重新分配高度、放大主要关系或改用聚焦构图——这是“上挤下空”，不是留白。

### 间距阶梯

只使用三档间距，页内保持一致：

```css
var(--tta-gap-sm)  /* 22px，单元内部、标题区内部 */
var(--tta-gap-md)  /* 34px，相关单元之间 */
var(--tta-gap-lg)  /* 56px，标题区与主关系区之间、主辅分栏之间 */
```

### 横向节奏

- 主辅分栏使用约 7:5 或 1.2:0.8 的比例；只有真正的对照才用 1:1。
- 左右分栏中，文字明显短于图片或主视觉时默认用 `.tta-copy-center` 垂直居中。
- 大卡片中的文字明显少于可用高度时，在卡片内部垂直居中；不要扩大卡片后仍将全部文字挤在左上角。时间线、表格和长清单除外。

### 留白规则

- 留白围绕视觉重心聚集，给它呼吸；不要把剩余空间均匀稀释到每一条缝隙——均匀稀释就是无效留白。
- 页面明显空时，先放大主要文字或视觉，再考虑装饰。
- 清爽不等于将内容缩在页面上方。

### 跨页节奏

正常 8–10 页至少使用 4 个构图家族；相邻两页不使用同一家族的同一轮廓。缩略图中两页剪影相同时，改其中一页的家族或重心位置。

## 构图家族

先判断内容关系，再选家族。每个家族的 starter 已经实现正确的重心和容量，优先从它们开始。

| 家族 | 内容关系 | starters | 重心与容量 |
| --- | --- | --- | --- |
| 聚焦 | 一个判断最重要 | statement、quote-focus、metric-spotlight、step-focus、section、ending | 单点居中；一句主张加一段支撑，不为了填满增加三张小卡 |
| 对照 | 两者差异或取舍 | comparison、bleed-split | 中轴两侧，只有一侧使用色调面；每侧标题加一段或三条内短列表，不继续嵌套多层面板 |
| 顺序 | 连续动作或循环 | sequence（2–4 步）、process-rail（4 阶段总览）、cycle（循环） | 每列短横线、引用句和底注；不要用一根贯穿全宽的色线穿过列间空白。节点只承担编号或时间、标题和一句说明 |
| 主次 | 一主多辅 | feature-grid、editorial-feature、problem-canvas | 主单元占约一半面积；辅助项用 hairline 列表，不用等权小卡 |
| 关系 | 多路输入汇聚或对象关系 | converge、relationship-map、hierarchy-tree | 中心或终点是唯一结论；连线表达关系，不把因果改写成卡片列表 |
| 证据 | 截图或材料支撑判断 | title-media、evidence、annotated-showcase、browser-showcase、media-collage | 媒体占至少一半面积；注释不超过三条，不用装饰图替代真实证据 |
| 数据 | 指标与趋势 | data | 一个主指标或一张主图；指标不超过四个，图注一行 |

## 字号与文字节奏

1920×1080 舞台按照投影内容处理：

- `h1`：阻塞下限 48px；常规页面标题 64–80px；statement、section、ending 等聚焦页主标题 88–108px。
- `h2`：阻塞下限 32px；单元标题常规 34–48px。`h3` 至 `h6`：阻塞下限 28px。
- 普通说明正文：阻塞下限 24px；默认 `var(--tta-text-body)`，即 28px。
- 图注、来源、表头、代码和短标签：阻塞下限 20px。
- 只有元素自身声明 `data-microcopy="index"` 或 `data-microcopy="meta"` 的短编号、辅助元数据可以低至 18px。
- 多行中文主标题使用 `var(--tta-leading-display)` 和 `var(--tta-tracking-display)`，默认约 1.14 行高、-0.02em 字距。
- 普通正文使用 `var(--tta-leading-body)`，默认约 1.5 行高。
- 可见文字与可确定纯色背景的对比度至少为 2.5:1。

文字密度上限：

- 单段说明不超过 3 行；并列单元的解释不超过 2 行。
- 整页可见正文（不含标题、编号和标签）约不超过 220 字；超过先删冗余或拆页。
- 内容放不下时，先删除冗余、拆页或改变构图，不能缩小观众文字。

优先使用以下 token：

```css
var(--slide-bg)
var(--ink)
var(--ink-2)
var(--ink-3)
var(--border)
var(--surface)
var(--surface-2)
var(--accent)
var(--accent-fill)
var(--accent-soft)
var(--accent-strong)
var(--accent-alt)
var(--accent-warm)
var(--surface-radius)
var(--surface-radius-sm)
var(--media-radius)
var(--font-zh)
var(--font-ui)
var(--tta-text-body)
var(--tta-text-compact)
var(--tta-text-caption)
var(--tta-leading-display)
var(--tta-leading-body)
var(--tta-tracking-display)
var(--tta-gap-sm)
var(--tta-gap-md)
var(--tta-gap-lg)
```

## 布局和表面组件

### 布局

- `.tta-stack`：纵向 flex；局部设置 `--stack-gap`。
- `.tta-stack[data-direction="row"]`：横向排列。
- `.tta-stack[data-align="center|end"]`：交叉轴对齐。
- `.tta-main-fill`：使用剩余纵向空间。
- `.tta-copy-center`：短文案列垂直居中。
- `.tta-grid`：12 列语义网格；通过 `--grid-columns` 和 `--grid-gap` 调整。

`data-layout` 只用于几何检查，不选择页面模板，也不限制子元素。

### 标题区

`.tta-head` 是标准标题区：label、标题和可选引导段之间的节奏已经固定，页面只需要决定标题字号：

```html
<header class="tta-head">
  <span class="tta-label">family</span>
  <h1 data-fit data-min-size="52">标题</h1>
  <p class="tta-lede">可选的一到两行引导。</p>
</header>
```

通栏刊头和双发丝对照：

```html
<div class="tta-mast">
  <span class="tta-mast-kicker">Brief / 场合</span>
  <span class="tta-mast-end">Vol. 01</span>
</div>
<div class="tta-hair-pair">
  <header class="tta-head" data-hair="under">…</header>
  <div class="tta-split" data-rule="vert" data-hair="over">
    <div><h2>左栏</h2><p>一句对照。</p></div>
    <div><h2>右栏</h2><p>一句对照。</p></div>
  </div>
</div>
```

- `.tta-lede`：主标题下的副标题。整句斜体，字重略重于正文（runtime `500`），使用强调色（默认 `--accent-warm`）做颜色渲染，最多两行。不要把副标题写成灰色正文再斜一下。
- `.tta-rule`：聚焦页使用的强调短尺，跟在主张之后，一页最多一处。
- `.tta-mast`：通栏刊头。左英文 kicker（`.tta-mast-kicker`），右斜体尾标（`.tta-mast-end`，收尾页写 `End`）。放在 `.tta-slide` 下，不要塞进标题流。一页最多一处；有刊头时不要再重复 `.tta-label`。
- `.tta-hair-pair`：上块 `data-hair="under"`（下沿发丝）+ 下块 `data-hair="over"`（上沿发丝），中间留出一条空隙。用来分开标题区和对照正文，不要和 `.tta-rule` 粗尺叠用。
- `.tta-split`：两栏对照。竖发丝写 `data-rule="vert"`。栏题加粗，说明用次级色。

### 表面

`.tta-panel` 和 `.tta-surface` 默认是无边框静面。优先使用面积、位置、柔和底色和留白建立层级：

```html
<div class="tta-grid feature-grid" data-layout>
  <article class="tta-panel" data-tone="accent">…</article>
  <article class="tta-panel" data-stroke="hairline">…</article>
</div>
```

- `data-tone="soft|accent|ink"`：选择表面色调。
- `data-stroke="hairline|strong"`：只在确实需要边界时使用。
- 默认一页最多一个主深色面。

一组辅助说明默认不使用一排小卡片，使用 hairline 注释列表：

```html
<div class="tta-notes">
  <div class="tta-note"><strong>观察</strong><p>一句说明。</p></div>
  <div class="tta-note"><strong>含义</strong><p>一句说明。</p></div>
</div>
```

浅色比较或特征卡之后不追加通栏深色结论条。将材料已经支持的结论放进标题、重点单元，或放进 hairline 分隔后的共享说明。不要将轻盈页面截断成“卡片 + 页脚通知”。

### 编辑信号零件（可选）

这些 class 是单页零件，不是默认皮肤。需要时从现有 starter 改 DOM 接上；不要每页都开。

- `.tta-folio`：章节开场号，不是连续幻灯片序号。只写在章节开场页，大号淡化、压在标题后面；编号放在 `.tta-slide` 下并加 `data-layer="back"`，不要插在标题流里当一行小字。开场页只放一句判断和必要引导。**开场页后面至少再做一页把该章内容铺开**（对照、引用、步骤、表或切开的卡片）。下一章的 `02` 不得紧挨着 `01`。一套 8–12 页里，章节开场通常 4–5 个，其余是内容页。
- `.tta-chapters`：顶栏章节导航。当前项写 `aria-current="page"`，其余保持灰色。导航是示意，不要做成需要脚本的真链。
- `.tta-claim-rail`：左侧大判断、右侧错落要点。右侧用 `.tta-notes` 细横线，不用圆点列表。强调词包在 `.tta-mark` 里，不要整句上色。不要把提示句写成页眉。
- `.tta-rule-over`：粗线压在文字块上方。一页最多一处；不要和竖色轨同时抢。
- `.tta-quote[data-rail="warm"]`：小暖色竖轨加粗体判断句。`.tta-quote[data-rail="none"]` 去掉默认左轨，留给横线压字。`.tta-claim-line` 是更短的色轨判断句。
- `.tta-copy-card`：有色矩形（默认 `--accent-fill`，不要用 `data-tone="soft"` 洗成近白）。文案沉在卡内左下，右上淡圆环用 `data-motif="ring"`。圆环要用和底色分开的辅助色（更深的 `--accent-warm` 或浅色内圈），不要和浅紫底糊成一块。要切开 16:9 时，把卡片放在 `.tta-slide` 下：`data-split="band"` 占下半场，`data-split="stage"` 从顶栏以下铺满。不要把卡片塞进标题下面的剩余空隙。文字挤时先加内边距和分栏间距，不要把标题和三列检查项塞进同一窄格。
- `.tta-cut-cell`：梯形/切角分区。两格时加 `data-cols="2"`，左右切开剩余舞台；每格只放 icon、标题和一句说明。

`statement` 示范 folio 与荧光笔，`editorial-feature` 示范顶栏与文案卡，`quote-focus` 示范横线压字与旁注，`problem-canvas` 示范旁注加荧光笔，`data` 示范三线表，`cycle` 示范机制手绘。它们仍然属于原来的构图家族。

### 笔记强调零件

荧光笔、旁注、三线表和手绘结构图。内容页从这里取至少一处接到现有 starter 的 DOM 上；不要另起一套皮肤，也不要替换照片、文案卡和章节开场。同一页不超过两种强调。`.tta-highlight` 仍是行底洗色；短语色块用 `.tta-marker`。

- `.tta-marker`：行内荧光笔。默认椭圆色块，左右已留空距。`data-shape="oval"|"rect"`；`data-tone="yellow|green|coral|blue|magenta"`。黄、珊瑚红、蓝用来点短词，不要整段刷。
- `.tta-ann`：短语旁的箭头小标。必填 `data-note` 和 `data-dir`（`n|ne|e|se|s|sw|w|nw`）。`data-tone="coral|blue|green|amber|magenta"`。已经包了 `.tta-marker` 时写 `data-mark="none"`，避免两层底色。箭头几何来自 neat-annotations（MIT），字体跟随当前主题。标语离开舞台边缘，避免被 `.tta-slide` 裁切。
- `.tta-table[data-style="rules"]`：三线表。顶线、表头下线、底线，无竖线。焦点行写 `tr[data-focus="true"]`，用 `accent-alt` 洗一行，不要每行都洗。
- `.tta-diagram` + `.tta-scribble`：机制页内联 SVG。路径用 `.tta-scribble`，`data-tone="blue|magenta|green|coral"`。抖线滤镜写在当前页 SVG 的 `<filter>` 里并给唯一 id，不要依赖 runtime 全局滤镜。SVG 文字或旁边的 HTML 负责标签；这算一张图，不替代真实照片或界面截图。

```html
<span class="tta-ann" data-dir="n" data-tone="coral" data-mark="none" data-note="正反馈">
  <span class="tta-marker" data-tone="coral">越忙越重试</span>
</span>

<table class="tta-table" data-style="rules">
  <thead>
    <tr><th>指标</th><th>今晚</th><th>平时</th></tr>
  </thead>
  <tbody>
    <tr><td>均值</td><td>80ms</td><td>76ms</td></tr>
    <tr data-focus="true"><td>P99</td><td>3.1s</td><td>420ms</td></tr>
  </tbody>
</table>

<svg class="tta-diagram" viewBox="0 0 640 220" role="img" aria-label="纪要不会自动进入成品">
  <defs>
    <filter id="wobble-this-slide" x="-12%" y="-12%" width="124%" height="124%">
      <feTurbulence baseFrequency="0.018" numOctaves="1" seed="6" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="1.2"/>
    </filter>
  </defs>
  <g filter="url(#wobble-this-slide)">
    <rect class="tta-scribble" data-tone="coral" x="36" y="48" width="170" height="100"/>
    <rect class="tta-scribble" data-tone="blue" x="430" y="48" width="170" height="100"/>
    <path class="tta-scribble" d="M216 98 L410 98"/>
  </g>
  <text x="78" y="108" font-size="28">纪要</text>
  <text x="478" y="108" font-size="28">成品</text>
</svg>
```

## 0.0.1 版式纪律

第一轮现场样张收束后的硬规则。和上面的组件说明冲突时，以本节为准。

### 章节节奏

`.tta-folio` 是章节开场号，不是连续页码。`01` 开场后面至少一页把该章内容铺开，再进入 `02`。不要让大号 `01`、`02`、`03` 连着各占一页。

### 主副标题

`h1` + `.tta-lede` 出现时，副标题整句斜体，并用强调色做颜色渲染，不能看起来像灰色正文字。中文斜体往往不明显，颜色必须先被看见。标题使用当前主题的中文字重 `650`，不要退回浏览器默认的细字或假粗。需要刊头时用 `.tta-mast`，不要手写一套页眉。

### 强调空距

斜体、粗体强调、下划线、波浪线、高亮、非黑强调色，左右都留空距。用 `.tta-em`、`.tta-highlight`、`.tta-mark`、`.tta-wave`、`.tta-marker`，不要手搓贴死相邻字。`.tta-wave` 的浪线必须能看清。荧光笔色块用 `.tta-marker`，不要和行底 `.tta-highlight` 叠在同一词上。

### 过程列

四步总览不要用一根贯穿全宽、穿过列间空白的色线。每列用短横线（`.tta-rule-over` 只拉列宽）、引用句、底下说明；需要时再在列下配图。`.tta-track` 默认不断全宽线；旧式连线才写 `data-connect="line"`。

### 配色

一套演示的 accent 与 accent-warm 必须同属一色相。`dusty-plum` 的暖色是深紫，不是陶土棕。不要一页紫、一页棕。

### 内容与图

不要做组件目录 demo。要有具体汇报场合；页眉只留业务判断，不要写提示句。每个内容模块至少一张图。照片只用无水印、足够清晰的来源（Pexels / Unsplash 原图）；概念角色走 tta-visual 的火柴人与暖黄边牧。

## 0.0.2 笔记强调

0.0.1 仍然有效。内容页再点一处笔记强调，让判断短词、对照表和机制关系能被投影看见。

- 内容页至少有一处：`.tta-marker`、`.tta-ann`、`.tta-table[data-style="rules"]` 或 `.tta-scribble`。
- 章节开场可以只在 `.tta-lede` 里点一个短词。
- 整套 8–12 页至少覆盖荧光笔、旁注、三线表或焦点行、机制手绘中的三类。
- 同一页不超过两种强调。黄、珊瑚红、蓝用来点短词，不要整段刷。
- 选择器和 HTML 写法见上文「笔记强调零件」。常用 starter 已经带上对应结构；换文案时保留标记。

## 0.0.3 刊头简报

0.0.1 和 0.0.2 仍然有效。刊头、双发丝和点阵底是**可选方向**，不要改成默认清新皮肤。

- 方向名：`press-folio`。推荐 token 与 `editorial-story` 相同（dusty-plum / editorial / soft），不另写一套 CSS 变量。
- 开场或对照页复制 `press-folio` starter：`.tta-mast` + `.tta-hair-pair` + `data-bg="dot-grid"`。有刊头时不要再写 `.tta-label`。
- 收尾页若用刊头，右标写 `End`，左标写 `Close` 或场合英文。
- `comparison` 仍可只用双发丝、不用刊头；`statement` 仍是清新开场。
- 衬线包是 OFL 的 Noto Serif SC 简体子集。未安装时回退宋体；安装必须先问用户，再 `fonts install --yes`。

## 0.0.5 有色窗

0.0.1–0.0.3 仍然有效。有色窗是证据页可选模板，接到现有 `.tta-bleed`，不是新默认皮肤，也不是第七个方向。

- starter：`color-window`。椭圆窗 `data-window="arch"`，矩形窗 `data-window="frame"`。
- 有刊头、章节顶栏或发丝时必须 `data-inset="shot"`。有 `.tta-chapters` 时把章节钉在 `.chrome` 顶部。
- `.tta-lede` 用强调色做整句颜色渲染；中文斜体靠 `font-synthesis`。
- 选择器和 HTML 写法见下文「媒体与证据」。

## 背景与局部装饰

### 页面背景

`.tta-slide` 默认使用 `grid-fade`：暖白画布和局部淡网格。网格在缩略图中应当可辨认，但不能与正文竞争。

- `data-bg="grid-fade"`：默认局部网格。
- `data-bg="grid-wide"`：系统图和关系图的宽网格。
- `data-bg="grid-full"`：明确需要统一坐标场时使用，不是默认值。
- `data-bg="grid-cell"`：可选的浅色大方格底纹，低对比、铺满舞台；只在当前页需要坐标纸质感时使用，**不要**把它改成全站默认，也不要替换 `grid-fade`。
- `data-bg="dot-grid"`：可选的点阵底，低对比、铺满舞台。需要瑞士/坐标气质时使用，**不要**改成全站默认，也不要替换 `grid-fade`。
- `data-bg="soft-spotlight|block-field"`：有意选择的柔和背景。
- `data-bg="media-owned"`：媒体接管一侧或整页。
- `data-bg="plain"`：明确需要纯净底色。

普通内容页不能因为留白较多就关闭网格。网格是这套视觉语言的一部分，关掉它的页面在整套演示中会显得突兀。

### 卡片点纹理和几何

只给一个主要表面添加一种局部装饰，位置跟随构图的空区：内容重心在左下时装饰在右上，重心在右上时装饰在左下。不要默认固定在右上角，也不要装饰所有表面。

```html
<article
  class="tta-surface"
  data-decor="dots"
  data-decor-pos="bottom-right">
  …
</article>
```

`data-decor-pos` 支持 `top-left`、`top-right`、`bottom-left`、`bottom-right`，使用时总是明确写出。

几何 motif 使用：

```html
<article class="tta-surface" data-motif="ring" data-motif-pos="top-right">
  <span class="tta-shape-window" aria-hidden="true"></span>
  …
</article>
```

`data-motif` 支持 `ring`、`triangle`、`slash`。同一表面不能同时使用 dots 和 motif。装饰伪元素不能承载文字或含义。

## 流程、关系和数据

### 流程

`.tta-timeline` 或 sequence starter 适合 2–4 个连续动作。`process-rail` 是四阶段总览：每列短横线、引用句和底注，不要贯穿全宽的色线；每个节点只承担编号或时间、标题和一句说明。共享规则放在轨道之外，只出现一次。需要不改 starter 结构时，也可以使用 `.tta-track`。

路线不是卡片墙。位置、连线、留白和一处强调已经可以表达顺序。

### 系统闸门零件（可选）

同样只在当前页需要时使用，不要当成技术页默认皮肤。

- `.tta-geo`、`.tta-geo-sq`、`.tta-geo-ring`：圆与方几何。方用 `--accent-warm`，圈用 `--ink` 描边。轻微位移写 `data-motion="nudge"`，页面局部 CSS 即可；不要接 tta-motion 视频。装饰放在 `.tta-slide` 下并标记 `data-decoration`。
- `.tta-table[data-style="construct"]`：细黑框表。左列是色块标签，焦点行写 `data-focus="true"`。不要把每一行都做成色块。
- `.tta-table[data-style="rules"]`：三线表。顶线、表头下线、底线；焦点行同样写 `data-focus="true"`。
- `.tta-gate`：四模块横排。三栏「不做」加一栏 `data-hit="true"`「只做」；每栏上小标、中大字、下短说明。
- `.tta-stagger`：三张并排但位置错开的卡。每张只放标题和一句说明。
- `.tta-chart`：少柱、有焦点柱，焦点写 `data-focus="true"`。不要引入新图表库。

### 关系

`.tta-relationship`、`.tta-relationship-node` 和 `.tta-relationship-link` 只提供几何。真实标签和解释保留为 DOM 文字；连接线可以使用装饰性内联 SVG。不要将页面内容藏进 JSON schema 或 canvas。

### 数据

- `.tta-metric`、`.tta-metric-value`、`.tta-metric-label`：单个指标；指标本身不需要面板包裹，直接排在版面上更轻。
- `.tta-chart`、`.tta-chart-bar`：简单柱状关系。少柱，焦点柱使用 `data-focus="true"`。
- `.tta-table`：紧凑表格。需要左列色块标签和一行焦点时，使用 `data-style="construct"`。对照指标、只要横线时，使用 `data-style="rules"`。
- `.tta-quote`：引文和可选 `<cite>`。竖色轨用 `data-rail="warm"`，横线压字时用 `data-rail="none"` 并搭配 `.tta-rule-over`。
- `.tta-code`：代码面板。
- `.tta-highlight`：短行内底洗高亮。短语色块用 `.tta-marker`。主副标题（`h1` + `.tta-lede`）：副标题整句斜体，并用强调色（如 `--accent-warm`）。斜体、粗体强调、下划线、波浪线、高亮、非黑强调色都要左右留空距；`.tta-em`、`.tta-highlight`、`.tta-mark`、`.tta-wave`、`.tta-marker` 已带这段空距。`.tta-wave` 不要做成几乎看不见的细线。同一页不要三种强调一起抢。不要把 demo 口吻的提示句写成页眉。

图表必须使用真实数值和可见来源。需要坐标轴、刻度和复杂标注时，直接使用 HTML/CSS 或内联 SVG。

## 媒体与证据

`.tta-media` 是标准媒体框。图片和视频默认 `object-fit:cover`；文档、图表和产品截图需要完整显示时使用 `data-media-fit="contain"`。

`.tta-browser` 提供浏览器外壳。只有浏览器 chrome 能够帮助观众理解证据时才使用。

项目素材使用 `../assets/...` 相对路径，并添加准确的 `alt`。截图、数据、界面和文档保持保真。

媒体与文字的平衡：

- 媒体是证据主角时占至少一半版面宽度，或直接接管一侧；不要把证据缩成文字墙旁边的小缩略图。
- 媒体不足版面三分之一时，换成聚焦或主次构图，让文字成为主角，媒体只作点缀。
- 文字一侧默认垂直居中，长度不超过媒体高度的阅读容量。

媒体主动接管一侧时使用：

```html
<div class="tta-bleed tta-media" data-side="right">…</div>
```

`.tta-bleed` 支持 `data-side="left|right"` 和可选的 `data-cut="diagonal"`。`.tta-media` 支持自然、弱化、黑白处理，以及 `left-fade|right-fade|bottom-ink|accent-wash` overlay 和 `soft-edges|fade-bottom` mask。

有色窗接到现有 `.tta-bleed`，不要另起一套媒体系统。椭圆窗写 `data-window="arch"`，矩形窗写 `data-window="frame"`，两种都是可用的证据模板。同一张本地照片：窗外用 `.tta-window-extend` 做线感延展，窗内用 `.tta-window-pane` 保持饱和色。主体溢出窗框时再加 `data-break="out"`，并用 `.tta-window-fill-break`。有刊头、章节顶栏或发丝时必须写 `data-inset="shot"`：窗体落到右侧配图槽，不要顶到页面上沿，也不要压住顶栏横线。有 `.tta-chapters` 时上沿 120px，章节钉在 `.chrome` 顶部，不要和标题一起垂直居中。角落只留短标，不要把判断压进窗里。默认 fresh-default 皮肤不动。

```html
<div class="tta-bleed tta-media" data-side="right" data-window="arch" data-inset="shot">
  <img class="tta-window-extend" src="../assets/photos/example.jpg" alt="" aria-hidden="true">
  <div class="tta-window-pane">
    <img class="tta-window-fill" src="../assets/photos/example.jpg" alt="可核验的现场证据">
  </div>
</div>
```

`data-bleed="left|right|top|bottom|full"` 只用于有意触达页面边缘的内容。跨越安全区的纯装饰标记 `data-decoration`。

图标使用项目 `assets/icons/` 中的本地 SVG，不使用 emoji、远程图标字体或远程 SVG。

## 页面局部 CSS

页面 marker 内的每个 selector 都以自己的 slide scope 开始：

```css
.s-problem .feature-grid { --grid-columns: 12; align-items: stretch; }
.s-problem .feature-main { grid-column: span 7; }
.s-problem .feature-proof { grid-column: span 5; }
```

组件类负责共享行为，页面类负责当前构图。现有组件无法表达时可以直接改变 DOM 和局部 CSS。

## 页面完成检查

- 主要判断一眼可见，视觉重心只有一个，页面关系不是由多层容器代替。
- 主单元与次单元面积差明显，没有等权卡片墙。
- 标题后的主关系区使用 55%–70% 纵向空间并垂直居中，没有上挤下空。
- 留白围绕重心聚集，不是均匀稀释的无效留白。
- 左右分栏中的短文案默认垂直居中。
- 标题区使用 `.tta-head`，标题和正文使用统一 token，没有极紧行高和字距。
- 正文没有超过密度上限，没有通过缩小字号解决内容过载。
- 媒体是主角时占至少一半版面，没有小缩略图配文字墙。
- 页面保持默认局部网格，除非媒体或纯净底色明确接管。
- 点纹理或几何装饰只出现在一个主要表面，位置明确写出并跟随构图空区。
- 浅色比较或特征区之后没有通栏深色结论条；没有重复深色面或厚重描边。
- 真实媒体、数据、引文和来源保持保真。
- 内容页有一处笔记强调；同一页不超过两种强调。
