# Changelog

## Unreleased

### Runtime

- Windows 上把 junction 当成链接拒绝，避免 runtime 同步写到目录外。

## 0.0.6 — 2026-08-14

修混合 PPTX 导出的舞台缩放和原生字溢出。HTML 仍是规范成品；确认预览后的交付仍是 HTML 加 PPTX。

### PPTX

- 导出时冻结舞台缩放，按实际舞台矩形截图，并把坐标按舞台尺寸映射到 16:9。
- 多行换行文本留在底图，不再叠一层原生文本框。
- 估宽会撑破文本框的单行字也留在底图；原生框不再写入行距，避免裁切字脚。

### 版本

GitHub Release 与 `VERSION` 为 `0.0.6`。

## 0.0.5 — 2026-08-13

把有色窗接到现有 bleed，并把确认预览后的收束改成 HTML 加 PPTX。默认清新皮肤和刊头简报不变。

### 有色窗

- 新 starter `color-window`。公开 starter 现为 26 个。
- `.tta-bleed` 支持 `data-window="arch"|"frame"`，可选 `data-break="out"`。
- 有顶栏时必须 `data-inset="shot"`。有章节顶栏时把导航钉在 `.chrome` 顶部。
- `.tta-lede` 用强调色做整句颜色渲染，中文斜体靠 `font-synthesis`。

### 流程

- 用户确认正式预览后，构建 `演示文稿.html`，再导出 `演示文稿.pptx`。HTML 仍是规范成品；PPTX 是默认混合交付，不再是“只有用户明确要求才导出”。
- `status` 在 HTML 已写出、PPTX 缺失或落后时返回 `export-pptx`；两者都现成才 `complete`。
- PPTX 导出前等待页面加载完成，避免 Chrome 尚未解析完就截层。
- `doctor` 检查是否安装 `python-pptx`。

### 版本

GitHub Release 与 `VERSION` 为 `0.0.5`。

## 0.0.4 — 2026-08-13

CLI 与打包清单跟公开版本对齐，并在 Windows 上按常见安装路径查找 Chrome。默认清新皮肤和 0.0.3 刊头简报不变。

### 版本

- `package_version` 与 CLI `--version` 读取 `VERSION`，不再写死 `1.0.0`。
- GitHub Release 与 `VERSION` 为 `0.0.4`。

### 浏览器

- `chrome_binary()` 会查 `CHROME_BIN`、PATH，以及 Windows / macOS 常见安装位置。本机有 Chrome 时，预览和构建可以做浏览器校验。
- 校验窗口按 1920×1080 打开。刊头、章节导航、荧光笔、lede 和三线表表头按零件字号与强调色校验，不套正文对比度地板。

## 0.0.3 — 2026-08-13

把刊头、双发丝和点阵底收成可选的刊头简报方向，并加上授权后才下载的衬线包。默认清新皮肤不变。

### 样式

- 新方向 `press-folio`（刊头简报）。推荐 token 与 `editorial-story` 相同，不另写一套变量。
- 新 starter `press-folio`：通栏 `.tta-mast`、`.tta-hair-pair`、`data-bg="dot-grid"`。公开 starter 现为 25 个。
- 有刊头时安全区下移；标题字重 650；lede 保持斜体。

### 字体包

- Skill 内嵌 `assets/fonts/manifest.json` 与 OFL，不内嵌 woff2。
- `fonts status` / `fonts install --yes`：先问用户，再下载 Noto Serif SC 简体子集到 `~/.tta-ppt/fonts`。
- 未授权时回退宋体，不阻塞预览。

### 版本说明

GitHub Release 与 `VERSION` 为 `0.0.3`。该 tag 的树里 `package_version` 与 CLI `--version` 仍为 `1.0.0`。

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
