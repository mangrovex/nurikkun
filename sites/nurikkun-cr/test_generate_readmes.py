import tempfile
import unittest
from pathlib import Path

from generate_readmes import END, START, update


class TestReadmes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.main = self.root / "README.md"
        self.detail = self.root / "addons/README.md"
        self.detail.parent.mkdir()
        self.original = f"Manual\n{START}\n{END}\nCréditos\n"
        for path in (self.main, self.detail):
            path.write_text(self.original, encoding="utf-8")
        self.module("addons/red", depends=["sale_subscription"])

    def module(self, folder, **fields):
        path = self.root / folder / "__manifest__.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {"name": "Red", "version": "20.0.1.0.0", **fields}
        path.write_text(repr(data), encoding="utf-8")
        return path

    def test_check_and_regenerate(self):
        self.assertTrue(update(self.root, {}, check=True))
        self.assertEqual(self.main.read_text(), self.original)
        self.assertEqual(self.detail.read_text(), self.original)
        self.assertTrue(update(self.root, {}))
        self.assertFalse(update(self.root, {}))
        self.assertFalse(update(self.root, {}, check=True))
        for path in (self.main, self.detail):
            self.assertTrue(path.read_text().startswith(f"Manual\n{START}"))
            self.assertTrue(path.read_text().endswith(f"{END}\nCréditos\n"))

    def test_catalog_changes(self):
        cr = self.module(
            "third_party/l10n_cr/fiscal", depends=["red"], summary="A | B\n<C>"
        )
        self.module("third_party/oca/report")
        self.module("addons/hidden", installable=False)
        update(self.root, {"red": {"intro": "Conexión"}})
        main = self.main.read_text()
        self.assertIn("3 módulos instalables", main)
        self.assertIn("2 requieren Enterprise", main)
        self.assertIn("(addons/red/)", main)
        self.assertNotIn("hidden", main)
        detail = self.detail.read_text()
        self.assertIn("(./red/) | Conexión", detail)
        self.assertIn(r"(../third_party/l10n_cr/fiscal/) | A \| B &lt;C&gt;", detail)
        self.assertIn("(../third_party/oca/report/)", detail)
        cr.unlink()
        self.module("addons/red", name="Nueva red", version="20.0.2.0.0")
        update(self.root, {})
        self.assertIn("Nueva red", self.main.read_text())
        self.assertIn("20.0.2.0.0", self.detail.read_text())
        for path in (self.main, self.detail):
            self.assertNotIn("fiscal/", path.read_text())

    def test_bad_markers_prevent_partial_update(self):
        for invalid in ("", END + START, START + START + END):
            self.detail.write_text(invalid)
            with self.assertRaisesRegex(ValueError, "markers"):
                update(self.root, {})
            self.assertEqual(self.main.read_text(), self.original)
