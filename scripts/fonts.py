"""Optional Noto Serif SC pack: detect, ask, then download after --yes."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "assets" / "fonts" / "manifest.json"
DEFAULT_CACHE = Path.home() / ".tta-ppt" / "fonts"
CHUNK = 64 * 1024
USER_AGENT = "tta-ppt-font-pack/0.0.5"


Fetch = Callable[[str], bytes]


def manifest_path() -> Path:
    override = os.environ.get("TTA_PPT_FONTS_MANIFEST")
    return Path(override) if override else DEFAULT_MANIFEST


def cache_dir() -> Path:
    override = os.environ.get("TTA_PPT_FONTS_CACHE")
    return Path(override) if override else DEFAULT_CACHE


def load_manifest(path: Path | None = None) -> dict:
    target = path or manifest_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Font pack manifest is unreadable: {target}: {error}") from error
    errors = pack_metadata_errors(data, target)
    if errors:
        raise SystemExit("Font pack manifest is invalid:\n- " + "\n- ".join(errors))
    return data


def pack_metadata_errors(data: object, path: Path | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["manifest root must be an object"]
    if data.get("schema_version") != "tta-ppt.fonts/v1":
        errors.append("schema_version must be tta-ppt.fonts/v1")
    if data.get("license") != "OFL-1.1":
        errors.append("license must be OFL-1.1")
    files = data.get("files")
    if not isinstance(files, list) or len(files) < 2:
        errors.append("manifest must list at least two font files")
        return errors
    seen: set[str] = set()
    for index, item in enumerate(files):
        prefix = f"files[{index}]"
        if not isinstance(item, dict):
            errors.append(prefix + " must be an object")
            continue
        filename = str(item.get("filename") or "")
        url = str(item.get("url") or "")
        digest = str(item.get("sha256") or "")
        size = item.get("size")
        if not filename.endswith(".woff2") or "/" in filename or "\\" in filename:
            errors.append(prefix + " filename must be a bare woff2 name")
        if filename in seen:
            errors.append(prefix + " filename is duplicated")
        seen.add(filename)
        if not url.startswith("https://cdn.jsdelivr.net/fontsource/fonts/noto-serif-sc@"):
            errors.append(prefix + " url must be the pinned Fontsource jsDelivr file")
        if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
            errors.append(prefix + " sha256 must be 64 lowercase hex characters")
        if not isinstance(size, int) or size <= 0:
            errors.append(prefix + " size must be a positive integer")
    if path is not None:
        folder = path.parent
        binaries = sorted(item.name for item in folder.glob("*.woff2"))
        if binaries:
            errors.append("skill tree must not contain font binaries: " + ", ".join(binaries))
    return errors


def _font_search_roots() -> list[Path]:
    roots: list[Path] = []
    windir = os.environ.get("WINDIR")
    if windir:
        roots.append(Path(windir) / "Fonts")
    local = os.environ.get("LOCALAPPDATA")
    if local:
        roots.append(Path(local) / "Microsoft" / "Windows" / "Fonts")
    roots.extend(
        [
            Path.home() / "Library" / "Fonts",
            Path("/Library/Fonts"),
            Path("/usr/share/fonts"),
            Path("/usr/local/share/fonts"),
        ]
    )
    return roots


def detect_system_serif() -> bool:
    if os.environ.get("TTA_PPT_IGNORE_SYSTEM_FONTS") == "1":
        return False
    patterns = ("NotoSerifSC*", "NotoSerifCJK*SC*", "NotoSerifCJKsc*")
    for root in _font_search_roots():
        if not root.is_dir():
            continue
        try:
            for pattern in patterns:
                if next(root.glob(pattern), None) is not None:
                    return True
                if next(root.glob("**/" + pattern), None) is not None:
                    return True
        except OSError:
            continue
    return False


def _file_ok(path: Path, record: dict) -> bool:
    if not path.is_file():
        return False
    if path.stat().st_size != int(record["size"]):
        return False
    return hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]


def cached_files(manifest: dict | None = None) -> dict[str, Path]:
    pack = manifest or load_manifest()
    folder = cache_dir()
    found: dict[str, Path] = {}
    for record in pack["files"]:
        path = folder / str(record["filename"])
        if _file_ok(path, record):
            found[str(record["filename"])] = path
    return found


def project_font_files(project: Path, manifest: dict | None = None) -> dict[str, Path]:
    pack = manifest or load_manifest()
    folder = project / "assets" / "fonts"
    found: dict[str, Path] = {}
    for record in pack["files"]:
        path = folder / str(record["filename"])
        if _file_ok(path, record):
            found[str(record["filename"])] = path
    return found


def consent_path() -> Path:
    return cache_dir() / "consent.json"


def consent_granted() -> bool:
    path = consent_path()
    if not path.is_file():
        return False
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return payload.get("accepted") is True


def font_face_css(project: Path) -> str:
    directory = project / "assets" / "fonts"
    regular = directory / "NotoSerifSC-400.woff2"
    semibold = directory / "NotoSerifSC-600.woff2"
    if not regular.is_file() or not semibold.is_file():
        return ""
    template = (
        '@font-face{font-family:"Noto Serif SC";'
        'src:url("../assets/fonts/%s") format("woff2");'
        "font-weight:%s;font-style:normal;font-display:swap}"
    )
    return (
        template % (regular.name, "400")
        + template % (semibold.name, "600")
        + template % (semibold.name, "650")
    )


def serif_pack_ready(project: Path | None = None) -> bool:
    if detect_system_serif():
        return True
    if project is not None and font_face_css(project):
        return True
    return False


def fetch_url(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=120) as response:
        chunks: list[bytes] = []
        total = 0
        while True:
            piece = response.read(CHUNK)
            if not piece:
                break
            chunks.append(piece)
            total += len(piece)
            if total > 8 * 1024 * 1024:
                raise SystemExit("Font download exceeded the 8 MB safety limit.")
        return b"".join(chunks)


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix="." + path.name + ".", suffix=".tmp", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def install_plan(manifest: dict | None = None) -> dict:
    pack = manifest or load_manifest()
    files = []
    total = 0
    for record in pack["files"]:
        total += int(record["size"])
        files.append(
            {
                "filename": record["filename"],
                "url": record["url"],
                "sha256": record["sha256"],
                "size": record["size"],
                "font_weight": record.get("font_weight"),
            }
        )
    return {
        "ok": False,
        "needs_authorization": True,
        "pack": pack["pack"],
        "license": pack["license"],
        "cache": str(cache_dir()),
        "bytes": total,
        "files": files,
        "instruction": (
            "先问用户是否安装 Noto Serif SC 刊头衬线包（OFL-1.1，约 3 MB，写入用户目录 ~/.tta-ppt/fonts）。"
            "用户同意后再运行 fonts install --yes。未授权时不要下载。"
        ),
    }


def _write_consent(pack: dict) -> None:
    payload = {
        "accepted": True,
        "at": datetime.now(timezone.utc).isoformat(),
        "pack": pack["pack"],
        "version": pack.get("version"),
        "license": pack["license"],
    }
    _atomic_write(consent_path(), (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def link_into_project(project: Path, manifest: dict | None = None) -> list[str]:
    pack = manifest or load_manifest()
    cached = cached_files(pack)
    copied: list[str] = []
    destination = project / "assets" / "fonts"
    destination.mkdir(parents=True, exist_ok=True)
    license_source = manifest_path().parent / "OFL.txt"
    if license_source.is_file():
        shutil.copyfile(license_source, destination / "OFL.txt")
    for record in pack["files"]:
        name = str(record["filename"])
        source = cached.get(name)
        if source is None:
            continue
        target = destination / name
        if not _file_ok(target, record):
            shutil.copyfile(source, target)
        copied.append(name)
    return copied


def install(*, yes: bool, project: Path | None = None, fetch: Fetch | None = None) -> dict:
    pack = load_manifest()
    if not yes:
        raise SystemExit("fonts install requires --yes after the user authorizes the download.")
    getter = fetch or fetch_url
    folder = cache_dir()
    folder.mkdir(parents=True, exist_ok=True)
    installed: list[str] = []
    for record in pack["files"]:
        name = str(record["filename"])
        target = folder / name
        if _file_ok(target, record):
            installed.append(name)
            continue
        data = getter(str(record["url"]))
        digest = hashlib.sha256(data).hexdigest()
        if digest != record["sha256"] or len(data) != int(record["size"]):
            raise SystemExit(
                "Font download failed verification for "
                + name
                + ": expected sha256 "
                + str(record["sha256"])
                + " size "
                + str(record["size"])
                + ", got "
                + digest
                + " size "
                + str(len(data))
            )
        _atomic_write(target, data)
        installed.append(name)
    _write_consent(pack)
    linked: list[str] = []
    if project is not None:
        linked = link_into_project(project, pack)
        from project import deck_path, require_project, validate_deck, write_project_theme

        resolved = require_project(project)
        deck = validate_deck(json.loads(deck_path(resolved).read_text(encoding="utf-8")))
        write_project_theme(resolved, deck)
    return {
        "ok": True,
        "pack": pack["pack"],
        "license": pack["license"],
        "cache": str(folder),
        "installed": installed,
        "linked": linked,
        "project": str(project) if project is not None else None,
    }


def status(project: Path | None = None) -> dict:
    pack = load_manifest()
    cached = cached_files(pack)
    linked = project_font_files(project, pack) if project is not None else {}
    ready = serif_pack_ready(project)
    return {
        "ok": True,
        "pack": pack["pack"],
        "license": pack["license"],
        "system": detect_system_serif(),
        "consent": consent_granted(),
        "cached": sorted(cached),
        "project_files": sorted(linked),
        "ready": ready,
        "needed": not ready,
        "cache": str(cache_dir()),
        "install_command": "fonts install --yes",
        "instruction": (
            "若 needed 为 true，先问用户是否安装刊头衬线包；用户同意后运行 fonts install --yes。"
            "未安装时回退宋体，不阻塞预览。"
        ),
    }
