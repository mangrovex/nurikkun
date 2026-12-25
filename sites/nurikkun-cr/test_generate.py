import tempfile
import unittest
from pathlib import Path

from generate import render


class CatalogTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def manifest(self, folder, technical_name, **values):
        path = self.root / folder / technical_name / "__manifest__.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {"name": "Módulo de prueba", "version": "20.0.1.0.0", **values}
        path.write_text(repr(data), encoding="utf-8")
        return path

    def test_add_change_remove(self):
        self.manifest("addons", "isp_example")
        cr = self.manifest("third_party/l10n_cr", "cabys")
        self.manifest("third_party/oca", "oca_example", installable=False)
        first = render(self.root)
        self.assertIn("Todos <span>2</span>", first)
        self.assertIn("Costa Rica <span>1</span>", first)
        self.assertIn("Catálogo CABYS", first)
        self.assertNotIn("oca_example", first)
        cr.unlink()
        self.manifest(
            "third_party/oca",
            "oca_example",
            category="Análisis",
            summary="Procesa datos",
            external_dependencies={"python": ["example-lib"]},
        )
        self.manifest(
            "addons",
            "isp_example",
            version="20.0.2.0.0",
            author="Autor",
            license="AGPL-3",
        )
        html = render(self.root)
        self.assertNotIn("Catálogo CABYS", html)
        self.assertIn("OCA <span>1</span>", html)
        self.assertIn("Costa Rica <span>0</span>", html)
        self.assertIn("<option>Análisis</option>", html)
        self.assertIn("20.0/third_party/oca/oca_example", html)
        for value in ("20.0.2.0.0", "Autor", "AGPL-3", "Procesa datos", "example-lib"):
            self.assertIn(value, html)
        self.assertEqual(html, render(self.root))

    def test_transitive_enterprise_and_cycles(self):
        self.manifest("addons", "child", depends=["parent"])
        self.manifest("addons", "parent", depends=["sale_subscription"])
        self.manifest("addons", "other", depends=["other"])
        html = render(self.root)
        self.assertEqual(html.count("<dd>Enterprise</dd>"), 2)
        self.assertEqual(html.count("<dd>Community</dd>"), 1)

    def test_escape_manifest_values(self):
        self.manifest(
            "addons",
            "example",
            name="<script>bad()</script>",
            category='x" onclick="bad',
        )
        html = render(self.root)
        self.assertIn("&lt;script&gt;bad()&lt;/script&gt;", html)
        self.assertNotIn("<script>bad()", html)
        self.assertNotIn(' onclick="bad', html)

    def test_reject_duplicate_names(self):
        self.manifest("addons", "example")
        self.manifest("third_party/oca", "example")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            render(self.root)

    def test_invalid_version_or_executable_manifest(self):
        path = self.manifest("addons", "example", version="19.0.1.0.0")
        with self.assertRaisesRegex(ValueError, "Expected an Odoo 20"):
            render(self.root)
        path.write_text("dict(name='Example')", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Invalid manifest"):
            render(self.root)
