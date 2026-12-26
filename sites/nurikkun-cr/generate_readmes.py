"""Refresh only the catalog blocks in the Nurikkun README files."""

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


def oca_origin(manifest):
    url = (manifest.get("website") or "").rstrip("/")
    match = re.fullmatch(r"https://github.com/OCA/([A-Za-z0-9_.-]+)", url)
    return f"[{cell(match[1])}]({url})" if match else "—"


def catalog(modules, enterprise, editorial, directory, scope=None):
    if scope:
        modules = {name: data for name, data in modules.items() if data[0] == scope}
        if not modules:
            return "No hay módulos instalables en este directorio."
        lines = [
            "**1 módulo instalable**"
            if len(modules) == 1
            else f"**{len(modules)} módulos instalables**"
        ]
    else:
        lines = [
            f"**{len(modules)} módulos instalables** · "
            f"{len(modules) - len(enterprise)} compatibles con Community · "
            f"{len(enterprise)} requieren Enterprise.",
        ]
    for group, (folder, title, _) in GROUPS.items():
        if scope and group != scope:
            continue
        names = sorted(k for k, (key, _) in modules.items() if key == group)
        if group == "oca":
            title += " (OCA)"
        path = os.path.relpath(folder, directory).replace(os.sep, "/")
        if not scope:
            lines.extend(["", f"### [{title}]({path}/) ({len(names)})"])
        columns = ["Módulo"]
        if directory == ".":
            columns.append("Nombre en Odoo")
        else:
            columns.extend(["Función", "Versión", "Licencia"])
        columns.append("Edición mínima")
        if scope == "oca":
            columns.append("Origen")
        lines.extend(
            [
                "",
                "| " + " | ".join(columns) + " |",
                "| " + " | ".join(["---"] * len(columns)) + " |",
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
            fields.append(edition)
            if scope == "oca":
                fields.append(oca_origin(manifest))
            lines.append("| " + " | ".join(fields) + " |")
        if scope:
            lines.extend(
                [
                    "",
                    "Antes de ejecutar los comandos de esta guía, define la lista de módulos en la misma terminal.",
                    "",
                    "```sh",
                    f"export {scope.upper()}_MODULES={','.join(names)}",
                ]
            )
            if scope == "oca":
                lines.append(
                    "export OCA_TEST_TAGS=" + ",".join(f"/{name}" for name in names)
                )
            lines.append("```")
    return "\n".join(lines)


def update(root, editorial, check=False):
    modules = read_modules(root)
    enterprise = enterprise_modules(modules)
    changes = {}
    targets = {
        ".": None,
        "addons": None,
        "third_party/l10n_cr": "cr",
        "third_party/oca": "oca",
    }
    for directory, scope in targets.items():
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
        body = catalog(modules, enterprise, editorial, directory, scope)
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
