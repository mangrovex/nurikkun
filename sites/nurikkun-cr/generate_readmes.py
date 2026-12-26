"""Refresh only the catalog blocks in the two Nurikkun README files."""

import argparse
import json
import os
import re
from html import escape

from generate import GROUPS, ROOT, SITE, enterprise_modules, read_modules

START = "<!-- catalog:start -->"
END = "<!-- catalog:end -->"


def cell(value):
    text = escape(" ".join(value.split()), quote=False)
    return re.sub(r"([\\|`*_\[\]~])", r"\\\1", text)


def catalog(modules, enterprise, editorial, directory):
    lines = [
        f"**{len(modules)} módulos instalables** · "
        f"{len(modules) - len(enterprise)} compatibles con Community · "
        f"{len(enterprise)} requieren Enterprise.",
    ]
    for group, (folder, title, _) in GROUPS.items():
        names = sorted(k for k, (key, _) in modules.items() if key == group)
        if group == "oca":
            title += " (OCA)"
        path = os.path.relpath(folder, directory).replace(os.sep, "/")
        lines.extend(["", f"### [{title}]({path}/) ({len(names)})", ""])
        if directory == ".":
            lines.extend(
                ["| Módulo | Nombre en Odoo | Edición mínima |", "| --- | --- | --- |"]
            )
        else:
            lines.extend(
                [
                    "| Módulo | Función | Versión | Licencia | Edición mínima |",
                    "| --- | --- | --- | --- | --- |",
                ]
            )
        for name in names:
            manifest = modules[name][1]
            edition = "Enterprise" if name in enterprise else "Community"
            fields = [f"[`{name}`]({path}/{name}/)"]
            if directory == ".":
                fields.append(cell(manifest["name"]))
            else:
                intro = editorial.get(name, {}).get("intro")
                fields.extend(
                    [
                        cell(intro or manifest.get("summary") or manifest["name"]),
                        cell(manifest["version"]),
                        cell(manifest.get("license", "LGPL-3")),
                    ]
                )
            lines.append("| " + " | ".join([*fields, edition]) + " |")
    return "\n".join(lines)


def update(root, editorial, check=False):
    modules = read_modules(root)
    enterprise = enterprise_modules(modules)
    changes = {}
    for directory in (".", "addons"):
        path = root / directory / "README.md"
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink: {path}")
        original = path.read_bytes().decode("utf-8")
        if (
            original.count(START) != 1
            or original.count(END) != 1
            or original.index(START) > original.index(END)
        ):
            raise ValueError(f"Invalid catalog markers: {path}")
        body = catalog(modules, enterprise, editorial, directory)
        result = (
            original.partition(START)[0]
            + f"{START}\n\n{body}\n\n{END}"
            + original.partition(END)[2]
        )
        if original != result:
            changes[path] = result
    for path, result in changes.items():
        print(f"{'Outdated' if check else 'Updating'}: {path.relative_to(root)}")
        if not check:
            path.write_bytes(result.encode("utf-8"))
    return bool(changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Fail on stale catalogs without writing"
    )
    args = parser.parse_args()
    copy = json.loads((SITE / "editorial.json").read_text(encoding="utf-8"))
    changed = update(ROOT, copy, args.check)
    raise SystemExit(args.check and changed)
