# 刊头衬线包

Skill 只内嵌清单和 OFL 文本，不内嵌 woff2。Noto Serif SC 的简体子集来自 Fontsource，许可证是 SIL Open Font License 1.1。

首次需要衬线标题时：

1. 问用户是否安装（约 3 MB，写入 `~/.tta-ppt/fonts`）。
2. 用户同意后再运行 `scripts/tta-ppt fonts install --yes`。
3. 已有项目时加上 `--project <项目>`，把字体链进 `assets/fonts/` 并写入 `@font-face`。

未授权或未安装时，页面回退华文宋体 / 宋体，不阻塞预览。不要下载未列入 `manifest.json` 的字体，也不要安装商业字体。
