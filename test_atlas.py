from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from atlas import links, scan, dot


class AtlasTests(TestCase):
    def test_skips_images_remote_and_code(self):
        text = "![x](a.md) [net](https://example.org/x.md) \x60[x](a.md)\x60\n~~~\n[x](a.md)\n~~~"
        self.assertEqual(list(links(text)), [])

    def test_nested_files(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "notes").mkdir()
            (root / "Start here.md").write_text("[a](notes/a.md#info)\n[bad](none.md)")
            (root / "notes/a.md").write_text("[start](../Start%20here.md)")
            result = scan(root)
            self.assertEqual(result["orphans"], [])
            self.assertEqual(result["broken"], ["Start here.md:2 -> none.md"])
            self.assertIn('  "Start here.md" -> "notes/a.md";', list(dot(result["links"])))
