import json, re, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pages"))
import build  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n"


def page(*blocks, **top):
    return build.Page({"title": "T", "sections": [{"title": "One", "blocks": list(blocks)}], **top}, top.pop("base", ".")).html()


class PageTest(unittest.TestCase):
    def demo(self):
        spec = ROOT / "pages/demo/tracker.json"
        return build.Page(json.loads(spec.read_text()), spec.parent).html()

    def test_no_script_and_no_network_file(self):
        out = self.demo()
        self.assertNotRegex(out, r"(?i)<script|<iframe|<link|\son[a-z]+=|@import")
        self.assertEqual([], [x for x in re.findall(r'(?:src|poster)="([^"]*)"', out) if not x.startswith("data:")])
        self.assertEqual([], [x for x in re.findall(r"url\(([^)]*)\)", out) if not x.startswith(("data:", "#"))])

    def test_each_sidebar_link_has_a_section(self):
        out = build.Page({"title": "T", "sections": [{"title": "Same"}, {"title": "Same"}, {"title": "¿?"}, {"title": "same 2"}]}, ".").html()
        links = re.findall(r'href="#([^"]+)"', out)
        self.assertEqual(links, re.findall(r'<section id="([^"]+)"', out))
        self.assertEqual(len(links), len(set(links)))

    def test_text_is_escaped(self):
        out = page({"type": "text", "md": "<img src=x onerror=1> [a](javascript:x) **b**"})
        self.assertNotIn("<img", out)
        self.assertNotIn('href="javascript', out)
        self.assertIn("<strong>b</strong>", out)

    def test_bad_address_state_and_type_stop_the_build(self):
        for block, text in (({"type": "item", "title": "x", "links": [{"text": "a", "url": "javascript:x"}]}, "address"),
                            ({"type": "item", "title": "x", "state": "ok"}, "unknown state"),
                            ({"type": "movie"}, "unknown block type"),
                            ({"type": "path", "title": "x"}, "needs the field"),
                            ({"type": "image", "src": "none.png", "alt": ""}, "file not found"),
                            ({"type": "flow", "nodes": [{"id": "a", "label": "A"}], "edges": [["a", "b"]]}, "unknown node")):
            with self.subTest(text), self.assertRaisesRegex(build.SpecError, text):
                page(block)

    def test_counts_and_the_state_of_the_section(self):
        steps = [{"text": "a", "state": "done"}, {"text": "b", "state": "you"}]
        out = page({"type": "path", "title": "P", "steps": steps})
        self.assertIn("1 of 2 done", out)
        self.assertIn('class="dot you"', out)
        self.assertIn(">1/2<", out)

    def test_media_is_in_the_page(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.png").write_bytes(PNG)
            (Path(d) / "v.mp4").write_bytes(b"video")
            out = build.Page({"title": "T", "sections": [{"title": "S", "blocks": [
                {"type": "video", "title": "V", "src": "v.mp4", "poster": "a.png"},
                {"type": "compare", "before": {"src": "a.png", "alt": "old"}, "after": {"src": "a.png", "alt": "new"}}]}]}, d).html()
        self.assertIn("data:video/mp4;base64,", out)
        self.assertEqual(3, out.count("data:image/png;base64,"))

    def test_a_block_does_not_take_the_style_of_its_content(self):
        out = page({"type": "item", "title": "x"}, {"type": "steps", "steps": [{"title": "a"}]})
        self.assertEqual(2, out.count('<div class="block">'))

    def test_spanish(self):
        out = page({"type": "path", "title": "P", "steps": [{"text": "a", "state": "done"}]}, lang="es")
        self.assertIn('<html lang="es">', out)
        self.assertIn("Listo", out)

    def test_command_gives_a_short_error(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "s.json").write_text("{}")
            r = subprocess.run([sys.executable, ROOT / "pages/build.py", f"{d}/s.json", "--out", f"{d}/o.html"], capture_output=True, text=True)
        self.assertEqual((1, "page: the spec needs 'title'"), (r.returncode, r.stderr.strip()))


if __name__ == "__main__":
    unittest.main()
