<p align="center">
  <img src="./readme-assets/readme-title.svg" width="100%" alt="tta-ppt：用最简单的方式，做出最好看的 PPT。">
</p>

<p align="center">
  <img src="./readme-assets/readme-showcase.png" width="100%" alt="01 先看效果：tta-ppt 生成的四套不同配色演示文稿，共十五张页面">
</p>

<p align="center">
  <img src="./readme-assets/readme-section-system.svg" width="100%" alt="02 tta-ppt 是什么">
</p>

tta-ppt 是一个给 Agent 使用的 PPT Skill。我们可以给它一个主题、一份文档或一组材料，它会直接创作可以全屏播放、离线打开的 16:9 HTML 演示文稿，并在确认预览后导出混合可编辑 PPTX。

当前公开版本 **0.0.6**：混合 PPTX 按 16:9 舞台截图，换行和过满的字留在底图。0.0.5 的有色窗与确认后交付 HTML 加 PPTX 仍在。0.0.4 的 Chrome 查找、0.0.3 的刊头简报和衬线包仍在。默认仍然是清新皮肤。完整条文见 `references/components.md`。

上面的十五张页面来自四套真实演示，分别使用黄色、钴蓝、苔绿和陶土色。它们共享同一套设计系统，但素材、密度和页面结构会跟着内容改变。

每张页面都是独立、可单独打开的 HTML 源文件。Agent 一次只创作或修改一页；tta-ppt 提供成熟组件、全局设计 token、真实浏览器检查和最终单文件构建。确认预览后交付 `演示文稿.html` 和 `演示文稿.pptx`。HTML 是规范成品；PPTX 是混合可编辑交付物。

| Agent 负责 | tta-ppt 负责 | 我们负责 |
| --- | --- | --- |
| 理解受众、组织叙事、逐页编写 HTML、选择素材与构图 | 舞台、缩放、设计 token、组件、素材内联与浏览器检查 | 确认创作方向和正式预览 |

<p align="center">
  <img src="./readme-assets/readme-section-model.svg" width="100%" alt="03 为什么性价比模型也能做好">
</p>

tta-ppt 的北极星是：低地板，高天花板。性价比模型可以从成熟的 HTML starter 和组件开始；更强的模型可以直接改变单页 DOM 与局部 CSS，不会被页面字段限制。

tta-ppt 把大任务拆成一个局部循环：

1. 参考材料或 Markdown 创作 brief。
2. 创建一张真实 HTML 页面。
3. 选择 starter、组合组件或完全自定义。
4. 用程序检查这一页的结构、素材和浏览器结果。
5. 回到整套预览调整顺序、拆页、合页或删除页面。

弱模型不需要同时维护整套页面结构；强模型也不需要为了一个新构图修改渲染程序。两者使用同一条渐进式路径：starter → 组合组件 → 修改局部 DOM/CSS → 完全自定义页面。

<p align="center">
  <img src="./readme-assets/readme-section-workflow.svg" width="100%" alt="04 怎么完成一套演示">
</p>

```text
主题或材料
  → 可选的 Markdown 创作参考
  → Agent 逐页编写 HTML
  → 单页检查与整套调整
  → 正式预览
  → 我们确认视觉
  → 演示文稿.html
  → 演示文稿.pptx
```

大纲只是参考，实际演示可以自然拆页、合页、改标题和重排。正式预览直接读取真实页面源码；预览和构建都不会重新生成或覆盖页面。对某一页不满意时直接告诉 Agent，它只修改对应的 `slides/<id>.html`，然后重新检查整套结果。

<p align="center">
  <img src="./readme-assets/readme-section-start.svg" width="100%" alt="05 怎么使用">
</p>

**方式一 · 执行命令**

```bash
npx skills add Aafff623/tta-ppt
```

**方式二 · 直接交给 Agent**

把下面这句话发给 Agent，让它完成安装：

```text
请安装这个 Skill：https://github.com/Aafff623/tta-ppt
```

安装完成后，调用名是 `tta-ppt`：

```text
[$tta-ppt] 帮我做一份关于这个主题的演示文稿。
```

新建演示时，我们可以选择通过对话一起整理大纲，或根据已有材料直接生成第一版。

适合产品介绍、设计方案、案例展示、教程、研究结论和项目汇报。它更适合有明确观点、需要现场讲述的内容，不会把长文机械切成几十张信息密集的页面。

<details>
<summary><strong>0.0.5 版式、有色窗与交付</strong></summary>

- `.tta-folio` 是章节开场号，不是连续页码；开场页后面至少一页内容。
- 主副标题：`.tta-lede` 整句斜体，使用强调色；中文斜体靠 `font-synthesis`。
- 斜体、粗体强调、下划线、波浪线、高亮、非黑强调色，左右都留空距。
- 四步总览用每列短横线、引用句和底注，不用贯穿全宽的色线。
- 一套演示的 accent 必须同属一色相。
- 文案针对具体汇报场合，不是组件目录。每个内容模块至少一张图。
- 内容页至少有一处荧光笔、旁注、三线表或机制手绘；整套覆盖其中三类。
- 常用 starter 已带对应结构；换文案时保留标记。`blank` 除外。
- `press-folio` 是第六个方向，不是默认。对照或开场页可复制刊头、双发丝和点阵底；不要铺到整套默认页。
- 衬线包是 OFL 的 Noto Serif SC。首次使用先问用户，再 `scripts/tta-ppt fonts install --yes`。未安装时回退宋体。
- 证据页可选用 `color-window`：接到现有 `.tta-bleed`，椭圆窗 `arch`、矩形窗 `frame`。有刊头、章节顶栏或发丝时必须 `data-inset="shot"`。不是新方向，也不改默认皮肤。
- 确认正式预览后构建 `演示文稿.html`，再导出 `演示文稿.pptx`。不要只交付 HTML。

完整条文在 `references/components.md`。共 26 个独立 starter、6 个方向。

</details>

<details>
<summary><strong>维护与本地检查</strong></summary>

```bash
scripts/tta-ppt doctor
scripts/tta-ppt fonts status
python3 -m unittest discover -s tests -p 'test_*.py'
```

</details>

<p align="center">
</p>

<p align="center"><sub>MIT License</sub></p>

## 从 oil-* 迁移

1. 删除旧安装：`rm -rf ~/.codex/skills/oil-* ~/.claude/skills/oil-*`
2. 删除旧配置：`rm -rf ~/.oil-cover ~/.config/oil-motion`（按需备份 API key）
3. 重新安装：`git clone https://github.com/Aafff623/tta-ppt.git ...`
4. 重新写入 API key 到新配置路径（`~/.config/tta-cover/`、`~/.config/tta-motion/`）
