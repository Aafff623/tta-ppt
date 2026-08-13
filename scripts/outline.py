"""Outline is deliberately a human-authored Markdown reference only."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

CATALOG_HEADING_RE = re.compile(
    r"^(?:目录|议程|概述|简介|引言|背景|项目背景|市场分析|现状分析|竞品分析|"
    r"产品介绍|未来展望|总结|结论|谢谢|致谢|"
    r"agenda|overview|background|introduction|market analysis|conclusion|summary|q\s*&\s*a)$",
    re.I,
)
TOPIC_LABEL_RE = re.compile(r"^[\w]{1,12}(?:分析|概述|介绍|背景|展望|总结)$")


def outline_path(project: Path) -> Path:
    return project / "outline.md"


def read_outline(project: Path) -> str:
    return outline_path(project).read_text(encoding="utf-8")


def outline_digest(project: Path) -> str:
    return hashlib.sha256(outline_path(project).read_bytes()).hexdigest()


def catalog_like_headings(markdown: str) -> list[str]:
    """Return outline headings that read as TOC labels rather than judgments."""
    found: list[str] = []
    for match in re.finditer(r"^(#{1,3})\s+(.+?)\s*$", markdown, re.M):
        title = match.group(2).strip()
        if CATALOG_HEADING_RE.match(title) or TOPIC_LABEL_RE.match(title):
            found.append(title)
    return found
