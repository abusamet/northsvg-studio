import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from northsvg_studio import *
from northsvg_studio.core import parse_prompt, scene_from_dict, validate_scene, NAVY, GOLD
from northsvg_studio.cli import main

class TestParse(unittest.TestCase):
    def test_circle(self): self.assertEqual(parse_prompt("red circle left").elements[0].kind,"circle")
    def test_color(self): self.assertEqual(parse_prompt("red circle").elements[0].fill,"#E63946")
    def test_position_left(self): self.assertLess(parse_prompt("circle left").elements[0].x,400)
    def test_position_right(self): self.assertGreater(parse_prompt("circle right").elements[0].x,400)
    def test_bangla_circle(self): self.assertEqual(parse_prompt("লাল বৃত্ত বামে").elements[0].kind,"circle")
    def test_bangla_color(self): self.assertEqual(parse_prompt("লাল বৃত্ত").elements[0].fill,"#E63946")
    def test_star(self): self.assertEqual(parse_prompt("gold star center").elements[0].label,"star")
    def test_square(self): self.assertEqual(parse_prompt("blue square").elements[0].kind,"rect")
    def test_triangle(self): self.assertEqual(parse_prompt("green triangle").elements[0].kind,"polygon")
    def test_heart(self): self.assertEqual(parse_prompt("pink heart").elements[0].kind,"path")
    def test_size_large(self): self.assertEqual(parse_prompt("large circle").elements[0].size,140)
    def test_size_small(self): self.assertEqual(parse_prompt("small circle").elements[0].size,40)
    def test_quoted_text(self): self.assertEqual(parse_prompt('circle "Hello"').text,"Hello")
    def test_music_audio(self): self.assertTrue(parse_prompt("circle music").audio)
    def test_animate(self): self.assertTrue(parse_prompt("circle animate").elements[0].animation)
    def test_rotate(self): self.assertEqual(parse_prompt("compass rotate").elements[0].animation,"rotate")
    def test_multi(self): self.assertGreaterEqual(len(parse_prompt("red circle left and gold star right").elements),2)
    def test_fallback(self): self.assertTrue(parse_prompt("something unknown").elements)
    def test_empty_raises(self):
        with self.assertRaises(ValueError): parse_prompt("  ")
    def test_background(self): self.assertEqual(parse_prompt("circle, red background").background,"#E63946")

class TestScene(unittest.TestCase):
    def test_from_dict(self): self.assertEqual(scene_from_dict({"title":"T","elements":[{"kind":"circle"}]}).title,"T")
    def test_from_dict_bad(self):
        with self.assertRaises(ValueError): scene_from_dict([])
    def test_validate_ok(self): self.assertEqual(validate_scene(template("logo")),[])
    def test_validate_size(self): self.assertTrue(validate_scene(Scene(width=0)))
    def test_validate_opacity(self): self.assertTrue(validate_scene(Scene(elements=[Element(opacity=2)])))
    def test_validate_anim(self): self.assertTrue(validate_scene(Scene(elements=[Element(animation="explode")])))

class TestGenerate(unittest.TestCase):
    def setUp(self): self.svg=bundle_svg('gold compass center rotate and red circle left, animate, music "NorthSVG"')
    def test_svg_root(self): self.assertTrue(self.svg.startswith("<svg"))
    def test_valid(self): self.assertTrue(validate_svg(self.svg)["valid"])
    def test_animation(self): self.assertIn("<animate",self.svg)
    def test_manifest(self): self.assertIn("audio",extract_manifest(self.svg)["modalities"])
    def test_text(self): self.assertIn("NorthSVG",self.svg)
    def test_gradient(self): self.assertIn("linearGradient",self.svg)
    def test_no_script(self): self.assertNotIn("<script",self.svg)
    def test_escape(self): self.assertNotIn("<b>",generate_svg(Scene(text="<b>x</b>")))
    def test_waveform(self): self.assertIn("polyline",waveform_svg())
    def test_waveform_empty(self):
        with self.assertRaises(ValueError): waveform_svg([])
    def test_spectrogram(self): self.assertIn("<rect",spectrogram_svg())
    def test_tones(self): self.assertEqual(len(tone_sequence()),6)
    def test_tones_major(self): self.assertEqual(len(tone_sequence("major")),8)
    def test_tones_bad(self):
        with self.assertRaises(ValueError): tone_sequence("nope")
    def test_manifest_missing(self):
        with self.assertRaises(ValueError): extract_manifest("<svg></svg>")

class TestTemplatesExport(unittest.TestCase):
    def test_templates_list(self): self.assertEqual(list_templates(),["poster","logo","chart","scene"])
    def test_poster(self): self.assertEqual(template("poster").height,1000)
    def test_logo(self): self.assertTrue(validate_svg(generate_svg(template("logo")))["valid"])
    def test_chart(self): self.assertEqual(len(template("chart").elements),5)
    def test_scene_audio(self): self.assertTrue(template("scene").audio)
    def test_bad_template(self):
        with self.assertRaises(ValueError): template("nope")
    def test_html(self): self.assertIn("<!doctype html>",export_html(bundle_svg("circle")))
    def test_react(self): self.assertIn("export default function NorthSvg",export_react(bundle_svg("circle")))
    def test_react_camel(self): self.assertIn("strokeWidth",export_react(bundle_svg("circle")))
    def test_react_bad_name(self):
        with self.assertRaises(ValueError): export_react("<svg/>","bad-name")
    def test_optimize_smaller(self):
        svg=bundle_svg("circle"); self.assertLessEqual(len(optimize_svg(svg)),len(svg))
    def test_optimize_valid(self): self.assertTrue(validate_svg(optimize_svg(bundle_svg("star")))["valid"])

class TestValidatorLLMCLI(unittest.TestCase):
    def test_reject_script(self): self.assertFalse(validate_svg("<svg><script>x</script></svg>")["valid"])
    def test_reject_js(self): self.assertFalse(validate_svg('<svg><a href="javascript:x"/></svg>')["valid"])
    def test_reject_onload(self): self.assertFalse(validate_svg('<svg onload="x"></svg>')["valid"])
    def test_reject_bad_xml(self): self.assertFalse(validate_svg("<svg>")["valid"])
    def test_llm_dry(self): self.assertTrue(LLMAdapter().plan("red circle")["dry_run"])
    def test_cli_demo(self): self.assertEqual(main(["demo","--out","/tmp/nsv.svg"]),0)
    def test_cli_template(self): self.assertEqual(main(["template","poster","--out","/tmp/nsv2.svg"]),0)
    def test_cli_validate(self): self.assertEqual(main(["validate","gold star"]),0)
    def test_cli_audio(self): self.assertEqual(main(["audio","--out","/tmp/nsv3.svg"]),0)
    def test_cli_export_react(self): self.assertEqual(main(["export","circle","--format","react","--out","/tmp/N.jsx"]),0)
    def test_version(self): self.assertEqual(VERSION,"0.1.0")
    def test_brand(self): self.assertEqual((NAVY,GOLD),("#0A1F44","#C9A227"))

if __name__=="__main__": unittest.main()
