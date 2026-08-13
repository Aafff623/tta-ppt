"""State-machine decisions without deriving pages from an outline."""
from __future__ import annotations

from pathlib import Path

from media_assets import scan_deck_media
from outline import catalog_like_headings, outline_digest, outline_path, read_outline
from project import read_deck, slide_path
from slide_html import Slide, parse_slide, style_advice
from state import input_manifest, read_state, write_state


AUTHORING_RULE = "每次只完成一张真实页面。先按照 references/components.md 确定聚焦、比较、顺序、汇聚、关系、证据或数据中的主要关系，再选择 starter。页面标题必须是该页的判断句，不能用「市场分析」这类目录词。必须替换全部示例文案、数值、来源和占位视觉，让 DOM/CSS 服务当前页的真实判断。内容页从荧光笔、旁注、三线表或机制手绘里取一处接到现有 DOM 上；完成并检查当前页后才能继续下一页。"
OUTLINE_RULE = "写一份简短创作参考：受众、场景、核心判断、证据和可能的叙事。不要写成页清单。若列出页面标题，每条必须是观众能同意或反对的判断句，不能用「市场分析」「项目背景」这类目录词。"


def _authoring_brief(project: Path) -> str:
    reference = read_outline(project).strip()
    return f"{reference}\n\n{AUTHORING_RULE}" if reference else AUTHORING_RULE


def _authoring_next(project: Path, command: callable) -> dict:
    return {
        "action": "author_slides",
        "brief": _authoring_brief(project),
        "slide_add_usage": (
            f"{command('slide', 'add', project, '<页面ID>', '--title', '<标题>')} "
            "[--starter <名称>] [--after <页面ID>]"
        ),
        "command_when_ready": command("preview", project),
    }


def status(project_value: Path, command: callable, *, intent: str = "continue", slide: str | None = None) -> dict:
    project, deck = read_deck(project_value)
    state = read_state(project)
    slide_validation: tuple[tuple[dict, str] | None, list[Slide]] | None = None
    if intent == "edit":
        if slide:
            try:
                index = int(slide) - 1
                relative = deck["slides"][index] if index >= 0 else None
            except (ValueError, IndexError):
                relative = next((item for item in deck["slides"] if Path(item).stem == slide), None)
            if not relative:
                raise SystemExit(f"Unknown slide: {slide}")
            next_step = {"action": "edit_slide", "command": None, "path": str(slide_path(project, relative)), "issues": [], "rerun": command("status", project, "--json")}
            phase = "editing_slide"
        else:
            next_step = {"action": "edit_outline", "command": None, "path": str(outline_path(project)), "rerun": command("status", project, "--json")}
            phase = "editing_outline"
    elif not state.get("outline_confirmed"):
        flagged = catalog_like_headings(read_outline(project))
        if state.get("outline_seed_sha256") == outline_digest(project) or flagged:
            brief = OUTLINE_RULE
            if flagged:
                brief += "当前目录词标题：" + "、".join(flagged) + "。"
            next_step = {
                "action": "edit_outline",
                "path": str(outline_path(project)),
                "brief": brief,
                "rerun": command("status", project, "--json"),
            }
            phase = "edit_outline"
        else:
            next_step = {"action": "ask_user_to_confirm_outline", "command": None, "artifact": str(outline_path(project)), "command_on_confirm": command("confirm", project, "outline")}
            phase = "needs_outline_confirmation"
    elif not deck["slides"]:
        next_step = _authoring_next(project, command)
        phase = "author_slides"
    elif (slide_validation := _validate_slides(project, deck, command))[0] is not None:
        next_step, phase = slide_validation[0]
    elif state.get("browser_manifest") == (current_manifest := input_manifest(project)) and isinstance(state.get("browser_issues"), dict):
        report = state["browser_issues"]
        findings = [
            *report.get("missingSafeArea", []),
            *report.get("invalidLayouts", []),
            *report.get("invalidBleeds", []),
            *report.get("invalidText", []),
            *report.get("visualFindings", []),
        ]
        first = next((item for item in findings if isinstance(item, dict)), {"reason": "browser-validation"})
        slide_id = str(first.get("slide") or Path(deck["slides"][0]).stem)
        relative = next((item for item in deck["slides"] if Path(item).stem == slide_id), deck["slides"][0])
        next_step = {
            "action": "edit_slide",
            "path": str(slide_path(project, relative)),
            "issues": findings or [report],
            "rerun": command("preview", project),
        }
        phase = "repair_browser"
    elif not (project / "预览.html").is_file() or state.get("preview_manifest") != current_manifest:
        # The author, not the program, decides when the open-ended deck is ready.
        next_step = _authoring_next(project, command)
        phase = "author_slides"
    elif not state.get("preview_confirmed"):
        next_step = {"action": "ask_user_to_confirm_preview", "command": None, "artifact": str(project / "预览.html"), "command_on_confirm": command("confirm", project, "preview")}
        phase = "needs_preview_confirmation"
    elif not (project / "演示文稿.html").is_file() or state.get("build_manifest") != current_manifest:
        next_step = {"action": "run_command", "command": command("build", project)}
        phase = "ready_to_build"
    elif not _pptx_current(project):
        next_step = {"action": "run_command", "command": command("export-pptx", project)}
        phase = "export_pptx"
    else:
        next_step = {"action": "complete", "command": None}
        phase = "complete"
    return {
        "schema_version": "tta-ppt.status/v1",
        "ok": True,
        "project": str(project),
        "phase": phase,
        "slides": len(deck["slides"]),
        "style_advice": style_advice(
            project,
            deck,
            slides=slide_validation[1] if slide_validation is not None else None,
        ),
        "next": next_step,
    }


def _validate_slides(
    project: Path,
    deck: dict,
    command: callable,
) -> tuple[tuple[dict, str] | None, list[Slide]]:
    slides: list[Slide] = []
    first_issue: tuple[dict, str] | None = None
    for relative in deck["slides"]:
        path = slide_path(project, relative)
        try:
            slides.append(parse_slide(path, Path(relative).stem))
        except SystemExit as error:
            if first_issue is not None:
                continue
            message = str(error)
            action = "fix_media" if any(
                phrase in message
                for phrase in ("asset", "URL", "path escapes slide assets")
            ) else "edit_slide"
            first_issue = ({
                "action": action,
                "path": str(path),
                "issues": [message],
                "rerun": command("status", project, "--json"),
            }, "repair_media" if action == "fix_media" else "repair_slide")
    if first_issue is not None:
        return first_issue, slides
    media = scan_deck_media(project, deck)
    errors = media.get("errors") or []
    if errors:
        first_file = str(errors[0].get("file") or deck["slides"][0])
        page_errors = [item for item in errors if item.get("file") == first_file]
        return ({
            "action": "fix_media",
            "path": str((project / first_file).resolve()),
            "issues": page_errors,
            "rerun": command("status", project, "--json"),
        }, "repair_media"), slides
    return None, slides


def _pptx_current(project: Path) -> bool:
    html = project / "演示文稿.html"
    pptx = project / "演示文稿.pptx"
    return html.is_file() and pptx.is_file() and pptx.stat().st_mtime >= html.stat().st_mtime


def confirm_outline(project: Path) -> None:
    write_state(project, outline_confirmed=True)


def confirm_preview(project: Path) -> None:
    state = read_state(project)
    if state.get("preview_manifest") != input_manifest(project):
        raise SystemExit("Preview confirmation is stale: deck, slides, assets, or runtime changed. Run preview again.")
    write_state(project, phase="ready_to_build", preview_confirmed=True)


def batch(projects: list[Path], command: callable) -> dict:
    payloads = [status(project, command) for project in projects]
    active = [item["next"] for item in payloads if item["next"]["action"] != "complete"]
    non_preview = [item for item in active if item["action"] != "ask_user_to_confirm_preview"]
    previews = [item for item in active if item["action"] == "ask_user_to_confirm_preview"]
    if non_preview:
        next_step = non_preview[0]
    elif previews:
        # One confirmation is one explicit user decision. Returning the first
        # project's real action keeps the batch contract executable; rerunning
        # batch advances to the next unconfirmed preview.
        next_step = previews[0]
    else:
        next_step = {"action": "complete", "command": None}
    return {"schema_version": "tta-ppt.batch/v1", "ok": True, "projects": payloads, "next": next_step}
