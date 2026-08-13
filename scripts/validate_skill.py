#!/usr/bin/env python3
"""Validate the public HTML-first tta-ppt package contract."""
from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
from pathlib import Path

from slide_html import parse_slide
from theme import theme_css
from workflow_contract import BATCH_NEXT_ACTIONS, STATUS_NEXT_ACTIONS, validate_next_step


ROOT = Path(__file__).resolve().parent.parent
STARTERS = ROOT / "assets" / "starters"
RUNTIME = ROOT / "assets" / "runtime"
REQUIRED_FILES = {
    "SKILL.md",
    "agents/openai.yaml",
    "manifest.json",
    "scripts/tta-ppt",
    "scripts/tta-ppt.cmd",
    "scripts/tta_ppt.py",
    "scripts/project.py",
    "scripts/outline.py",
    "scripts/html_urls.py",
    "scripts/slide_html.py",
    "scripts/state.py",
    "scripts/theme.py",
    "scripts/catalog.py",
    "scripts/workflow.py",
    "scripts/workflow_contract.py",
    "scripts/preview_deck.py",
    "scripts/build_deck.py",
    "scripts/cdp_validate.py",
    "scripts/media_assets.py",
    "scripts/pptx_export.py",
    "scripts/package_manifest.py",
    "scripts/doctor.py",
    "scripts/fonts.py",
    "assets/fonts/manifest.json",
    "assets/fonts/OFL.txt",
    "assets/fonts/README.md",
    "assets/runtime/deck.css",
    "assets/runtime/deck.js",
    "assets/runtime/theme.css",
    "assets/starter/deck.json",
    "references/evolution.md",
    "references/components.md",
    "references/illustration.md",
    "references/media.md",
    "references/programmatic-visuals.md",
    "references/troubleshooting.md",
}
EXPECTED_PYTHON = {
    "build_deck.py", "catalog.py", "cdp_validate.py", "doctor.py", "icon_registry.py",
    "html_urls.py", "media_assets.py", "outline.py", "package_manifest.py", "pptx_export.py",
    "preview_deck.py", "project.py", "slide_html.py",
    "state.py", "theme.py", "validate_skill.py", "workflow.py", "workflow_contract.py",
    "tta_ppt.py", "fonts.py",
}


def _validate_starter(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    tokens = set(re.findall(r"__[A-Z][A-Z0-9_]*__", text))
    if tokens != {"__ID__", "__TITLE__"}:
        errors.append(f"{path.relative_to(ROOT)}: starter tokens must be exactly __ID__ and __TITLE__")
        return
    if re.search(r"\son[a-z]+\s*=", text, re.I):
        errors.append(f"{path.relative_to(ROOT)}: inline event handlers are not allowed")
    scripts = re.findall(r"<script\b([^>]*)>(.*?)</script\s*>", text, re.I | re.S)
    if len(scripts) != 1 or "../runtime/deck.js" not in scripts[0][0] or scripts[0][1].strip():
        errors.append(f"{path.relative_to(ROOT)}: starter may load only ../runtime/deck.js")
    rendered = text.replace("__ID__", "starter-check").replace("__TITLE__", "Starter check")
    with tempfile.TemporaryDirectory(prefix="tta-ppt-starter-") as directory:
        project = Path(directory)
        (project / "slides").mkdir()
        shutil.copytree(RUNTIME, project / "runtime")
        output = project / "slides" / "starter-check.html"
        output.write_text(rendered, encoding="utf-8")
        try:
            parse_slide(output, "starter-check")
        except SystemExit as error:
            errors.append(f"{path.relative_to(ROOT)}: {error}")


def validation_errors() -> list[str]:
    errors: list[str] = []
    for relative in sorted(REQUIRED_FILES):
        if not (ROOT / relative).is_file():
            errors.append(f"missing required file: {relative}")

    wrapper = ROOT / "scripts" / "tta-ppt"
    if wrapper.is_file() and not os.access(wrapper, os.X_OK):
        errors.append("scripts/tta-ppt must be executable")

    starter_files = sorted(STARTERS.glob("*.html"))
    expected_starters = {
        "blank", "statement", "title-media", "comparison", "sequence", "data", "evidence", "section", "ending",
        "problem-canvas", "converge", "process-rail", "feature-grid", "annotated-showcase", "browser-showcase",
        "editorial-feature", "relationship-map", "hierarchy-tree", "cycle", "metric-spotlight", "quote-focus",
        "step-focus",         "bleed-split", "media-collage", "color-window", "press-folio",
    }
    actual_starters = {path.stem for path in starter_files}
    if actual_starters != expected_starters:
        errors.append("assets/starters must contain exactly the 26 public standalone starters")
    for path in starter_files:
        _validate_starter(path, errors)

    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8") if (ROOT / "SKILL.md").is_file() else ""
    components_path = ROOT / "references" / "components.md"
    components_text = components_path.read_text(encoding="utf-8") if components_path.is_file() else ""
    documented_actions = set(re.findall(r"`([a-z][a-z_]+)`", skill_text))
    for action in sorted(STATUS_NEXT_ACTIONS):
        if action not in documented_actions:
            errors.append(f"SKILL.md does not document workflow action: {action}")
    if BATCH_NEXT_ACTIONS != STATUS_NEXT_ACTIONS:
        errors.append("batch and single-project workflows must share one action vocabulary")

    actual_python = {
        path.name for path in (ROOT / "scripts").glob("*.py") if path.is_file()
    }
    unexpected_python = sorted(actual_python - EXPECTED_PYTHON)
    missing_python = sorted(EXPECTED_PYTHON - actual_python)
    if unexpected_python:
        errors.append("scripts contains files outside the 1.0 package surface: " + ", ".join(unexpected_python))
    if missing_python:
        errors.append("scripts is missing package files: " + ", ".join(missing_python))
    asset_directories = {
        path.name for path in (ROOT / "assets").iterdir() if path.is_dir()
    }
    if asset_directories != {"icons", "runtime", "starter", "starters", "fonts"}:
        errors.append("assets directories must be exactly icons, runtime, starter, starters, and fonts")

    runtime_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (RUNTIME / "deck.css", RUNTIME / "deck.js")
        if path.is_file()
    )
    if re.search(r"(?:https?:)?//", re.sub(r"https?://www\.w3\.org/2000/svg", "", runtime_text)):
        errors.append("runtime must not depend on remote URLs")
    if "1920px" not in runtime_text or "1080px" not in runtime_text:
        errors.append("runtime must declare the 1920 x 1080 stage")
    for token in (
        "tta-text-body", "tta-text-compact", "tta-text-caption",
        "tta-leading-display", "tta-leading-body", "tta-tracking-display",
    ):
        if f"--{token}" not in runtime_text:
            errors.append(f"runtime must declare the typography token: --{token}")
    for selector in (".tag", ".hl"):
        if re.search(rf"(?<![a-z0-9_-]){re.escape(selector)}(?:\b|::)", runtime_text, re.I):
            errors.append(f"runtime author-facing classes must stay in the tta-* namespace: {selector}")
    if ".tta-highlight" not in runtime_text:
        errors.append("runtime must expose the namespaced .tta-highlight helper")
    if ".tta-marker" not in runtime_text:
        errors.append("runtime must expose the namespaced .tta-marker helper")
    if ".tta-ann" not in runtime_text:
        errors.append("runtime must expose the namespaced .tta-ann helper")
    if '.tta-table[data-style="rules"]' not in runtime_text:
        errors.append("runtime must expose the three-rule .tta-table[data-style=rules] helper")
    if ".tta-scribble" not in runtime_text:
        errors.append("runtime must expose the namespaced .tta-scribble helper")
    if "HanziPen" in runtime_text:
        errors.append("runtime must not pin a handwriting webfont")
    if ".tta-copy-center" not in runtime_text:
        errors.append("runtime must expose the split-layout .tta-copy-center helper")
    if ".tta-main-fill" not in runtime_text:
        errors.append("runtime must expose the vertical-fill .tta-main-fill helper")
    for contract in (
        'data-bg="grid-wide"', 'data-bg="soft-spotlight"', 'data-bg="block-field"',         'data-bg="media-owned"',
        'data-bg="dot-grid"',
        '.tta-mast',
        '.tta-hair-pair',
        '.tta-bleed', '.tta-relationship', '.tta-relationship-node', '.tta-relationship-link',
        'data-decor="dots"', 'data-motif="ring"', '.tta-shape-window', 'data-media-treatment="mono"',
        'data-window="arch"', '.tta-window-pane', 'data-inset="shot"',
    ):
        if contract not in runtime_text:
            errors.append(f"runtime must expose the airy visual contract: {contract}")
    if not re.search(r"(?:4|四)\s*个及以上等宽(?:重复)?单元", components_text) or "第二层信息" not in components_text:
        errors.append("components.md must preserve the repeated-unit load and second-layer guidance")
    for contract in (
        "55%–70%", "浅色比较或特征卡", "垂直居中",
        'data-decor="dots"',         "tta-main-fill", "tta-copy-center", "tta-marker", "0.0.2 笔记强调", "0.0.3 刊头简报", "tta-mast", "dot-grid",
        "有色窗", "data-window", "data-inset=\"shot\"", "tta-chapters", "0.0.5 有色窗",
    ):
        if contract not in components_text:
            errors.append(f"components.md must preserve the design contract: {contract}")
    for contract in (
        "tta-tone", "最短执行路径", "slide add <项目> <页面ID>",
        "进入正式预览的条件", "只执行 next", "内容页至少有一处笔记强调", "保留 starter 里的荧光笔",
        "刊头简报", "fonts install --yes",
        "有色窗", "color-window", "data-inset=\"shot\"", "演示文稿.pptx",
    ):
        if contract not in skill_text:
            errors.append(f"SKILL.md must preserve the workflow contract: {contract}")
    if "只有用户明确需要 PowerPoint" in skill_text:
        errors.append("SKILL.md must export PPTX after confirmed preview, not only on explicit request")
    process_rail = STARTERS / "process-rail.html"
    process_source = process_rail.read_text(encoding="utf-8") if process_rail.is_file() else ""
    if process_source.count('class="step"') != 4 or process_source.count('class="rail-note"') != 1:
        errors.append("process-rail must model four overview steps and one shared second layer")
    starter_seeds = {
        "statement": "tta-marker",
        "problem-canvas": "tta-ann",
        "data": 'data-style="rules"',
        "cycle": "tta-scribble",
        "press-folio": "tta-mast",
        "color-window": "tta-window-pane",
    }
    for name, token in starter_seeds.items():
        source = (STARTERS / f"{name}.html").read_text(encoding="utf-8") if (STARTERS / f"{name}.html").is_file() else ""
        if token not in source:
            errors.append(f"{name} starter must seed notebook emphasis: {token}")
    press_source = (STARTERS / "press-folio.html").read_text(encoding="utf-8") if (STARTERS / "press-folio.html").is_file() else ""
    for token in ('data-bg="dot-grid"', "tta-hair-pair", "tta-mast-kicker", "tta-marker"):
        if token not in press_source:
            errors.append(f"press-folio starter must seed the editorial option: {token}")
    if "tta-label" in press_source:
        errors.append("press-folio starter must use mast instead of repeating tta-label")
    blank_source = (STARTERS / "blank.html").read_text(encoding="utf-8") if (STARTERS / "blank.html").is_file() else ""
    if "tta-marker" in blank_source or "tta-ann" in blank_source or "tta-scribble" in blank_source:
        errors.append("blank starter must stay unmarked so missing-notebook-mark remains testable")
    workflow_text = (ROOT / "scripts" / "workflow.py").read_text(encoding="utf-8")
    if "荧光笔、旁注、三线表或机制手绘" not in workflow_text:
        errors.append("authoring brief must require notebook emphasis on content pages")
    validator_text = (ROOT / "scripts" / "cdp_validate.py").read_text(encoding="utf-8")
    for contract in (
        "minimumFontSize", "data-microcopy", "readability.length",
        "minimumContrastRatio", "low-text-contrast", "contrast.length",
    ):
        if contract not in validator_text:
            errors.append(f"browser validator is missing the typography contract: {contract}")
    advice_text = (ROOT / "scripts" / "slide_html.py").read_text(encoding="utf-8")
    for contract in ("missing-notebook-mark", "thin-notebook-coverage", "missing-serif-pack", "missing-press-mast"):
        if contract not in advice_text:
            errors.append(f"style advice must flag notebook emphasis: {contract}")
    fonts_text = (ROOT / "scripts" / "fonts.py").read_text(encoding="utf-8") if (ROOT / "scripts" / "fonts.py").is_file() else ""
    for contract in ("requires --yes", "OFL-1.1", "~/.tta-ppt/fonts", "Noto Serif SC"):
        if contract not in fonts_text:
            errors.append(f"fonts pack must preserve the consent contract: {contract}")
    from fonts import pack_metadata_errors

    try:
        pack = json.loads((ROOT / "assets" / "fonts" / "manifest.json").read_text(encoding="utf-8")) if (ROOT / "assets" / "fonts" / "manifest.json").is_file() else {}
    except json.JSONDecodeError:
        pack = {}
    for item in pack_metadata_errors(pack, ROOT / "assets" / "fonts" / "manifest.json"):
        errors.append(item)
    valid_authoring = {
        "action": "author_slides",
        "brief": "brief",
        "slide_add_usage": "usage",
        "command_when_ready": "command",
    }
    for field in ("brief", "slide_add_usage", "command_when_ready"):
        invalid = {**valid_authoring, field: ""}
        try:
            validate_next_step(invalid, allowed_actions=STATUS_NEXT_ACTIONS, source="skill validation")
        except SystemExit:
            pass
        else:
            errors.append(f"workflow contract must reject empty author_slides field: {field}")
    expected_theme = theme_css({"theme": {"palette": "tta-yellow", "typography": "clean", "shape": "soft"}})
    theme_path = RUNTIME / "theme.css"
    if not theme_path.is_file() or theme_path.read_text(encoding="utf-8").strip() != expected_theme:
        errors.append("runtime/theme.css must match the default deck theme")
    starter_deck = ROOT / "assets" / "starter" / "deck.json"
    if starter_deck.is_file() and '"direction": "fresh-default"' not in starter_deck.read_text(encoding="utf-8"):
        errors.append("assets/starter/deck.json must declare the fresh-default direction")
    if "26 个真实独立 starter" not in skill_text or "4 类构图" not in skill_text:
        errors.append("SKILL.md must document the 26-starter, four-family visual workflow")
    return errors


def validate_skill() -> None:
    errors = validation_errors()
    if errors:
        raise SystemExit("tta-ppt skill validation failed:\n- " + "\n- ".join(errors))


def main() -> int:
    validate_skill()
    print("tta-ppt skill validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
