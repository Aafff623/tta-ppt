"""Regression coverage for the airy visual system without page contracts."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import tta_ppt  # noqa: E402
from project import init_project, read_deck  # noqa: E402
from theme import DIRECTIONS, theme_css, validate_theme  # noqa: E402
from workflow import confirm_outline  # noqa: E402


class AiryVisualSystemTests(unittest.TestCase):
    def test_directions_keep_theme_css_bytes_stable(self) -> None:
        tokens = {"palette": "ink-slate", "typography": "technical", "shape": "crisp"}
        with_direction = {**tokens, "direction": "fresh-default"}
        self.assertEqual(theme_css({"theme": tokens}), theme_css({"theme": with_direction}))
        self.assertEqual(validate_theme(tokens)["direction"], "fresh-default")
        self.assertEqual(set(DIRECTIONS), {
            "fresh-default", "editorial-story", "technical-system",
            "warm-friendly", "calm-research", "press-folio",
        })
        for direction in DIRECTIONS.values():
            self.assertTrue(direction["label"] and direction["description"])
            self.assertGreaterEqual(len(direction["principles"]), 3)
            self.assertEqual(set(direction["recommended"]), {"palette", "typography", "shape"})

    def test_direction_preset_then_explicit_override_preserves_standalone_sources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Theme")
            tta_ppt.slide_add(project, "one", "One", "statement", None)
            source = (project / "slides" / "one.html").read_bytes()
            parser = tta_ppt.parser()
            args = parser.parse_args(["theme", "set", str(project), "--direction", "technical-system", "--shape", "soft"])
            # Exercise the public process, including its order of updates.
            import subprocess
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "tta_ppt.py"), "theme", "set", str(project), "--direction", "technical-system", "--shape", "soft", "--compact"], text=True, capture_output=True, check=True)
            self.assertTrue(json.loads(result.stdout)["ok"])
            _, deck = read_deck(project)
            self.assertEqual(deck["theme"], {"direction": "technical-system", "palette": "ink-slate", "typography": "technical", "shape": "soft"})
            self.assertEqual(source, (project / "slides" / "one.html").read_bytes())
            self.assertEqual(args.direction, "technical-system")

    def test_panel_is_quiet_by_default_and_strokes_are_opt_in(self) -> None:
        css = (ROOT / "assets" / "runtime" / "deck.css").read_text(encoding="utf-8")
        self.assertIn(".tta-panel{padding:var(--panel-padding,32px);border:0", css)
        self.assertIn('.tta-panel[data-stroke="hairline"]{border:1px solid var(--border)}', css)
        self.assertIn('.tta-panel[data-stroke="strong"]{border:2px solid var(--ink)}', css)
        self.assertNotRegex(css, r"(?<![a-z0-9_-])\.tag(?:\b|::)")
        self.assertNotRegex(css, r"(?<![a-z0-9_-])\.hl(?:\b|::)")
        self.assertIn(".tta-highlight", css)

    def test_advice_is_optional_and_cannot_change_status_next(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Advice")
            confirm_outline(project)
            tta_ppt.slide_add(project, "one", "One", "feature-grid", None)
            path = project / "slides" / "one.html"
            path.write_text(path.read_text(encoding="utf-8").replace(
                "/* TTA-SLIDE-CSS:END */",
                ".s-one .extra-a{border:2px solid var(--ink)}.s-one .extra-b{border:2px solid var(--ink)}\n/* TTA-SLIDE-CSS:END */",
            ), encoding="utf-8")
            status = tta_ppt.status_payload(project)
            self.assertEqual(status["next"]["action"], "author_slides")
            self.assertTrue(status["style_advice"])
            self.assertNotIn("style_advice", status["next"])
            self.assertEqual(tta_ppt.slide_check(project)["style_advice"], status["style_advice"])

    def test_starters_have_guidance_families_and_copy_without_rewrite(self) -> None:
        listing = tta_ppt.starter_list()
        self.assertEqual(len(listing["starters"]), 26)
        self.assertEqual(set(listing["starters"]), set(listing["guidance"]))
        self.assertGreaterEqual(len(listing["composition_families"]), 4)
        self.assertEqual(set().union(*map(set, listing["composition_families"].values())), set(listing["starters"]))
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Starters")
            for index, name in enumerate(listing["starters"], 1):
                tta_ppt.slide_add(project, f"s{index}", name, name, None)
            self.assertEqual(len(tta_ppt.slide_check(project)["slides"]), 26)
            confirm_outline(project)

    def test_four_up_rails_with_repeated_second_layers_receive_advice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Rail load")
            tta_ppt.slide_add(project, "rail", "Rail", "process-rail", None)
            path = project / "slides" / "rail.html"
            text = path.read_text(encoding="utf-8")
            text = text.replace(
                "</article>",
                '<div class="guard">阶段护栏必须写出范围和证据。</div></article>',
            )
            path.write_text(text, encoding="utf-8")
            rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
            self.assertIn("overloaded-repeated-lanes", rules)

    def test_three_decorated_surfaces_receive_nonblocking_advice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Decor advice")
            confirm_outline(project)
            tta_ppt.slide_add(project, "one", "One", "statement", None)
            path = project / "slides" / "one.html"
            text = path.read_text(encoding="utf-8").replace(
                '<div class="slide-safe">',
                '<div class="slide-safe"><div class="tta-surface" data-decor="dots"></div><div class="tta-panel" data-motif="ring"></div><div class="tta-surface" data-motif="slash"></div>',
                1,
            )
            path.write_text(text, encoding="utf-8")
            result = tta_ppt.slide_check(project)
            self.assertEqual(tta_ppt.status_payload(project)["next"]["action"], "author_slides")
            self.assertIn("overdecorated-surfaces", {item["rule"] for item in result["style_advice"]})

    def test_mixed_surface_craft_is_advice_not_a_workflow_gate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Mixed craft")
            confirm_outline(project)
            tta_ppt.slide_add(project, "one", "One", "statement", None)
            path = project / "slides" / "one.html"
            path.write_text(path.read_text(encoding="utf-8").replace('<div class="slide-safe">', '<div class="slide-safe"><div class="tta-surface" data-decor="dots" data-motif="ring"></div>', 1), encoding="utf-8")
            self.assertEqual(tta_ppt.status_payload(project)["next"]["action"], "author_slides")
            self.assertIn("mixed-surface-decoration", {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]})

    def test_advice_understands_custom_card_walls_and_nested_dark_surfaces(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Custom advice")
            for slide_id in ("one", "two"):
                tta_ppt.slide_add(project, slide_id, slide_id, "feature-grid", None)
                path = project / "slides" / f"{slide_id}.html"
                text = path.read_text(encoding="utf-8")
                text = text.replace(
                    "/* TTA-SLIDE-CSS:END */",
                    f".s-{slide_id} .custom-grid{{display:grid;grid-template-columns:repeat(3,1fr)}}"
                    f".s-{slide_id} .custom-card{{border:1px solid #ddd;border-radius:12px;box-shadow:0 4px 12px #ddd}}"
                    f".s-{slide_id} .frame{{background:#17302b}}.s-{slide_id} .dark-a{{background:#22443b}}.s-{slide_id} .dark-b{{background:#10241f}}\n"
                    "/* TTA-SLIDE-CSS:END */",
                )
                text = text.replace('class="features"', 'class="features custom-grid"')
                text = text.replace('class="feature"', 'class="feature custom-card"')
                path.write_text(text, encoding="utf-8")
            rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
            self.assertIn("equal-card-wall", rules)
            self.assertIn("repeated-card-silhouette", rules)
            self.assertIn("nested-dark-surfaces", rules)

    def test_annotated_showcase_keeps_visible_example_copy_in_dom(self) -> None:
        starter = (ROOT / "assets" / "starters" / "annotated-showcase.html").read_text(encoding="utf-8")
        self.assertIn('<span class="artifact-label">关键证据或界面</span>', starter)
        self.assertNotIn('content:"关键证据或界面"', starter)

    def test_sequence_numbers_are_real_microcopy_text(self) -> None:
        starter = (ROOT / "assets" / "starters" / "sequence.html").read_text(encoding="utf-8")
        self.assertEqual(starter.count('class="step-number" data-microcopy="index"'), 4)
        self.assertNotIn("content:attr(data-step)", starter)
        self.assertNotIn("data-step=", starter)

    def test_pointing_portrait_and_purple_blue_kit_are_nonblocking_advice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Advice extras")
            confirm_outline(project)
            tta_ppt.slide_add(project, "one", "One", "statement", None)
            path = project / "slides" / "one.html"
            text = path.read_text(encoding="utf-8")
            text = text.replace(
                '<div class="slide-safe">',
                '<div class="slide-safe"><img alt="a person pointing at the chart" src="../assets/icons/arrow-right.svg">',
                1,
            )
            text = text.replace(
                "/* TTA-SLIDE-CSS:END */",
                ".s-one .hero{background:linear-gradient(135deg,#7c3aed,#3b82f6)}\n/* TTA-SLIDE-CSS:END */",
            )
            path.write_text(text, encoding="utf-8")
            result = tta_ppt.slide_check(project)
            self.assertEqual(tta_ppt.status_payload(project)["next"]["action"], "author_slides")
            rules = {item["rule"] for item in result["style_advice"]}
            self.assertIn("pointing-portrait", rules)
            self.assertIn("purple-blue-white-kit", rules)

    def test_repeated_visible_escape_sequences_require_semantic_intent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Escapes")
            tta_ppt.slide_add(project, "one", "One", "statement", None)
            path = project / "slides" / "one.html"
            original = path.read_text(encoding="utf-8")
            broken = original.replace("可被记住的主张。", r"first\nsecond\nthird")
            path.write_text(broken, encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "literal escape sequences"):
                tta_ppt.slide_check(project)
            path.write_text(original.replace("可被记住的主张。", r'<code data-literal-escape="true">first\nsecond\nthird</code>'), encoding="utf-8")
            self.assertEqual(tta_ppt.slide_check(project)["checked"], 1)

    def test_dusty_plum_warm_stays_in_plum_family(self) -> None:
        from theme import PALETTES
        warm = PALETTES["dusty-plum"]["accent-warm"].lower()
        self.assertEqual(warm, "#8e73d4")
        self.assertNotEqual(warm, "#d9a27d")

    def test_emphasis_spacing_and_track_opt_in_live_in_runtime(self) -> None:
        css = (ROOT / "assets" / "runtime" / "deck.css").read_text(encoding="utf-8")
        self.assertIn(".tta-em,.tta-lede em{color:var(--accent-warm);font-style:italic;padding:0 .42em}", css)
        self.assertIn('.tta-lede{max-width:940px;margin:0;color:var(--accent-warm);', css)
        self.assertIn("font-style:italic}", css)
        self.assertIn('.tta-track[data-connect="line"]::before', css)
        self.assertIn(".tta-track::before{content:none}", css)
        self.assertIn('.tta-slide[data-bg="dot-grid"]::before', css)
        self.assertIn(".tta-mast{", css)
        self.assertIn(".tta-slide:has(>.tta-mast) .slide-safe", css)
        self.assertIn(".tta-slide h1,.tta-slide h2{font-weight:650}", css)

    def test_notebook_emphasis_parts_live_in_runtime(self) -> None:
        css = (ROOT / "assets" / "runtime" / "deck.css").read_text(encoding="utf-8")
        self.assertIn(".tta-marker{", css)
        self.assertIn('.tta-marker[data-shape="rect"]', css)
        self.assertIn('.tta-marker[data-tone="yellow"]', css)
        self.assertIn('.tta-marker[data-tone="coral"]', css)
        self.assertIn('.tta-ann[data-dir="n"]::before', css)
        self.assertIn('.tta-ann[data-mark="none"]', css)
        self.assertIn('.tta-table[data-style="rules"]', css)
        self.assertIn('.tta-table[data-style="rules"] tr[data-focus="true"] td', css)
        self.assertIn(".tta-scribble{", css)
        self.assertIn(".tta-diagram{", css)
        self.assertNotIn("HanziPen", css)
        self.assertNotRegex(css, r"(?<![a-z0-9_-])\.ann(?:\b|::)")
        self.assertNotRegex(css, r"(?<![a-z0-9_-])\.marker(?:\b|::)")

    def test_content_slide_without_notebook_mark_receives_advice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Marks")
            tta_ppt.slide_add(project, "one", "One", "blank", None)
            rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
            self.assertIn("missing-notebook-mark", rules)
            path = project / "slides" / "one.html"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("BLANK SLIDE", '<span class="tta-marker" data-tone="yellow">BLANK SLIDE</span>'),
                encoding="utf-8",
            )
            rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
            self.assertNotIn("missing-notebook-mark", rules)

    def test_seeded_starters_cover_notebook_kinds_and_flag_thin_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = init_project(Path(directory) / "deck", "Coverage")
            tta_ppt.slide_add(project, "one", "One", "statement", None)
            rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
            self.assertNotIn("missing-notebook-mark", rules)
            for index in range(2, 7):
                tta_ppt.slide_add(project, f"s{index}", f"S{index}", "statement", None)
            rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
            self.assertIn("thin-notebook-coverage", rules)
            tta_ppt.slide_add(project, "ann", "Ann", "problem-canvas", None)
            tta_ppt.slide_add(project, "table", "Table", "data", None)
            tta_ppt.slide_add(project, "loop", "Loop", "cycle", None)
            rules = {item["rule"] for item in tta_ppt.slide_check(project)["style_advice"]}
            self.assertNotIn("thin-notebook-coverage", rules)


if __name__ == "__main__":
    unittest.main()
