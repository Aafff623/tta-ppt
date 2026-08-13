# Changelog

## 0.0.2 — 2026-08-13

把荧光笔、旁注、三线表和机制手绘接到现有 runtime，并写成内容页完成标准。0.0.1 的章节开场、文案卡和照片纪律仍然有效。

### 零件

- `.tta-marker`：黄 / 绿 / 珊瑚 / 蓝 / 品红荧光笔；`data-shape` 为椭圆或矩形。
- `.tta-ann`：短语旁箭头小标；与 marker 叠用时 `data-mark="none"`。
- `.tta-table[data-style="rules"]`：三线表；`tr[data-focus="true"]` 洗焦点行。
- `.tta-diagram` / `.tta-scribble`：机制页内联手绘路径。

### 流程

- 内容页至少有一处笔记强调；整套覆盖其中三类。
- 常用 starter 带上对应零件：`statement` 荧光笔、`problem-canvas` 旁注、`data` 三线表、`cycle` 手绘。`blank` 仍留白。
- 创作 brief 要求把笔记强调接到现有 DOM；换文案时保留标记。
- `style_advice` 对缺标记的页面给出 `missing-notebook-mark`，对覆盖不足的整套给出 `thin-notebook-coverage`。

### 版本说明

GitHub Release 与 `VERSION` 为 `0.0.2`。内部打包清单 `package_version` 仍为 `1.0.0`，CLI `--version` 仍报该值。

## 0.0.1 — 2026-08-13

threetwoa 二创后的第一版公开收束。现场样张是「开盘前案场口径对齐会」，不是组件目录。

### 版式

- `.tta-folio` 改为章节开场号：开场页后面至少一页内容，禁止 01/02/03 连排。
- `.tta-lede` 整句斜体并使用强调色。
- `.tta-em` / `.tta-highlight` / `.tta-mark` / `.tta-wave` 强制左右空距；波浪线可见。
- 四步总览改为每列短横线；`.tta-track` 默认不断全宽连线。
- `dusty-plum` 的 `accent-warm` 回到紫系（`#8E73D4`），不再用陶土棕串色。
- `.tta-copy-card` 使用有色底和对比圆环；`data-split="band"|"stage"` 切开舞台。
- 每个内容模块至少一张图；照片只用无水印原图。

### 版本说明

GitHub Release 与 `VERSION` 为 `0.0.1`。内部打包清单 `package_version` 仍为 `1.0.0`，CLI `--version` 仍报该值。
