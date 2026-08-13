"""Consent-gated font pack: no network, no binaries in the skill tree."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import fonts  # noqa: E402
import tta_ppt  # noqa: E402
from preview_deck import render_preview  # noqa: E402
from project import init_project, read_deck  # noqa: E402
from theme import DIRECTIONS, validate_theme, write_project_theme  # noqa: E402
from project import save_deck  # noqa: E402


def _tiny_pack(folder: Path) -> tuple[Path, dict[str, bytes]]:
    payloads = {
        "NotoSerifSC-400.woff2": b"font-a",
        "NotoSerifSC-600.woff2": b"font-b",
    }
    records = []
    for name, data in payloads.items():
        weight = 400 if "400" in name else 600
        url = (
            "https://cdn.jsdelivr.net/fontsource/fonts/noto-serif-sc@5.2.8/"
            "chinese-simplified-" + str(weight) + "-normal.woff2"
        )
        records.append(
            {
                "filename": name,
                "font_weight": weight,
                "url": url,
                "sha256": hashlib.sha256(data).hexdigest(),
                "size": len(data),
            }
        )
    manifest = {
        "schema_version": "tta-ppt.fonts/v1",
        "pack": "noto-serif-sc",
        "license": "OFL-1.1",
        "files": records,
    }
    path = folder / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path, payloads


class FontPackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.cache = root / "cache"
        self.manifest, self.payloads = _tiny_pack(root)
        self._old = {
            key: os.environ.get(key)
            for key in ("TTA_PPT_FONTS_CACHE", "TTA_PPT_FONTS_MANIFEST", "TTA_PPT_IGNORE_SYSTEM_FONTS")
        }
        os.environ["TTA_PPT_FONTS_CACHE"] = str(self.cache)
        os.environ["TTA_PPT_FONTS_MANIFEST"] = str(self.manifest)
        os.environ["TTA_PPT_IGNORE_SYSTEM_FONTS"] = "1"

    def tearDown(self) -> None:
        for key, value in self._old.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def test_skill_tree_ships_manifest_not_binaries(self) -> None:
        folder = ROOT / "assets" / "fonts"
        pack = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(fonts.pack_metadata_errors(pack, folder / "manifest.json"), [])
        self.assertEqual(list(folder.glob("*.woff2")), [])
        self.assertTrue((folder / "OFL.txt").is_file())

    def test_install_without_yes_does_not_download(self) -> None:
        def boom(url: str) -> bytes:
            raise AssertionError("must not fetch " + url)

        with self.assertRaises(SystemExit) as raised:
            fonts.install(yes=False, fetch=boom)
        self.assertIn("--yes", str(raised.exception))
        self.assertFalse(self.cache.exists())

    def test_install_yes_verifies_and_links_into_project(self) -> None:
        by_url = {record["url"]: self.payloads[record["filename"]] for record in json.loads(self.manifest.read_text(encoding="utf-8"))["files"]}

        def fetch(url: str) -> bytes:
            return by_url[url]

        project = init_project(Path(self.temporary.name) / "deck", "Fonts")
        tta_ppt.slide_add(project, "one", "One", "press-folio", None)
        result = fonts.install(yes=True, project=project, fetch=fetch)
        self.assertTrue(result["ok"])
        self.assertTrue(fonts.consent_granted())
        self.assertTrue((project / "assets" / "fonts" / "NotoSerifSC-400.woff2").is_file())
        theme = (project / "runtime" / "theme.css").read_text(encoding="utf-8")
        self.assertIn('@font-face{font-family:"Noto Serif SC"', theme)
        self.assertIn("../assets/fonts/NotoSerifSC-600.woff2", theme)
        preview = render_preview(project)
        rendered = preview.read_text(encoding="utf-8")
        self.assertIn("assets/fonts/NotoSerifSC-400.woff2", rendered)
        self.assertNotIn("../assets/fonts/NotoSerifSC-400.woff2", rendered)

    def test_press_folio_advice_asks_for_mast_and_serif_pack(self) -> None:
        project = init_project(Path(self.temporary.name) / "deck", "Press")
        tta_ppt.slide_add(project, "one", "One", "statement", None)
        _, deck = read_deck(project)
        deck["theme"] = validate_theme({**DIRECTIONS["press-folio"]["recommended"], "direction": "press-folio"})
        save_deck(project, deck)
        rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
        self.assertIn("missing-serif-pack", rules)
        self.assertIn("missing-press-mast", rules)
        tta_ppt.slide_add(project, "brief", "Brief", "press-folio", None)
        rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
        self.assertNotIn("missing-press-mast", rules)
        self.assertIn("missing-serif-pack", rules)

    def test_local_files_emit_font_face_without_network(self) -> None:
        project = init_project(Path(self.temporary.name) / "deck", "Local fonts")
        folder = project / "assets" / "fonts"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "NotoSerifSC-400.woff2").write_bytes(b"wOFF")
        (folder / "NotoSerifSC-600.woff2").write_bytes(b"wOFF")
        deck = json.loads((project / "deck.json").read_text(encoding="utf-8"))
        write_project_theme(project, deck)
        self.assertIn("font-weight:650", (project / "runtime" / "theme.css").read_text(encoding="utf-8"))
        self.assertTrue(fonts.serif_pack_ready(project))
        _, loaded = read_deck(project)
        self.assertEqual(loaded["title"], "Local fonts")


if __name__ == "__main__":
    unittest.main()
