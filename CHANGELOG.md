# Changelog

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
