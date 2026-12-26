import tempfile
import unittest
from pathlib import Path

from packaging.requirements import Requirement

from generate_requirements import render, update


def deps(*packages):
    return {"external_dependencies": {"python": list(packages), "bin": ["wkhtmltopdf"]}}


def packages(text):
    return [
        Requirement(line)
        for line in text.splitlines()
        if not line.startswith(("#", "-r"))
    ]


class RequirementsTests(unittest.TestCase):
    def test_scopes_bounds_and_deduplication(self):
        result = render(
            {
                "api": ("isp", deps("Requests>=2.32", "my_package", "my-package")),
                "cr": ("cr", deps("xmlsig", "pyOpenSSL", "openpyxl", "pandas")),
                "oca": (
                    "oca",
                    deps(
                        "XlsxWriter", "openpyxl", 'demo[extra]; python_version < "3.13"'
                    ),
                ),
            }
        )
        own = packages(result["requirements.txt"])
        self.assertEqual(
            own, [Requirement("my-package"), Requirement("requests>=2.31.0,>=2.32,<3")]
        )
        self.assertEqual(
            packages(result["third_party/l10n_cr/requirements.txt"]),
            [
                Requirement("openpyxl>=3.1.5"),
                Requirement("pandas>=2.2"),
                Requirement("pyOpenSSL"),
                Requirement("xmlsig==1.0.1"),
            ],
        )
        third = result["third_party/requirements.txt"]
        self.assertIn("-r l10n_cr/requirements.txt", third)
        self.assertEqual(
            packages(third),
            [
                Requirement('demo[extra]; python_version < "3.13"'),
                Requirement("XlsxWriter>=3.1.9"),
            ],
        )

    def test_invalid_entries(self):
        for raw in ("-r extra.txt", "foo @ https://example.org/a", "foo\nbar", "", 12):
            with (
                self.subTest(raw=raw),
                self.assertRaisesRegex(ValueError, "bad_module"),
            ):
                render({"bad_module": ("isp", deps(raw))})
        with self.assertRaises(ValueError):
            render({"bad_module": ("cr", {"external_dependencies": {"python": "abc"}})})

    def test_check_add_and_remove(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "third_party/l10n_cr").mkdir(parents=True)
            manifest = root / "addons/api/__manifest__.py"
            manifest.parent.mkdir(parents=True)
            data = dict(name="API", version="20.0.1.0.0")
            manifest.write_text(repr(data))
            own = root / "requirements.txt"
            self.assertTrue(update(root, check=True))
            self.assertFalse(own.exists())
            self.assertTrue(update(root))
            self.assertFalse(update(root, check=True))
            manifest.write_text(repr(data | deps("requests")))
            self.assertTrue(update(root))
            self.assertIn("requests", own.read_text())
            manifest.write_text(repr(data))
            self.assertTrue(update(root))
            self.assertNotIn("requests", own.read_text())
            self.assertFalse(update(root))
