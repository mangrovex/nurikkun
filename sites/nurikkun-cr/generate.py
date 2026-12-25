"""Build the static Nurikkun catalog using only the Python standard library."""

import ast
import json
import re
from html import escape
from pathlib import Path
from string import Template
from textwrap import indent

SITE = Path(__file__).resolve().parent
ROOT = SITE.parents[1]
SOURCE = "https://github.com/mangrovex/nurikkun/tree/20.0"
GROUPS = {
    "isp": (
        "addons",
        "Módulos propios",
        "Operación del ISP, integraciones y adaptaciones mantenidas por mangrovex.",
    ),
    "cr": (
        "third_party/l10n_cr",
        "Localización de Costa Rica",
        "Facturación electrónica, datos fiscales y tipos de cambio para Costa Rica.",
    ),
    "oca": (
        "third_party/oca",
        "Odoo Community Association",
        "Informes contables, filtros por periodo y exportación de hojas de cálculo.",
    ),
}
# The Odoo edition is not a manifest field. Track external Enterprise dependencies.
ENTERPRISE_DEPS = {"sale_subscription", "planning_field_service"}
DEFAULT_ICON = "M12 2l10 5v10l-10 5-10-5V7zM2 7l10 5 10-5M12 12v10"


def read_modules(root):
    modules = {}
    for group, (folder, _, _) in GROUPS.items():
        for path in sorted((root / folder).glob("*/__manifest__.py")):
            name = path.parent.name
            if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", name) or name in modules:
                raise ValueError(f"Invalid or duplicate module: {path}")
            if path.is_symlink() or path.parent.is_symlink():
                raise ValueError(f"Unexpected symlink: {path}")
            try:
                manifest = ast.literal_eval(path.read_text(encoding="utf-8-sig"))
            except (SyntaxError, ValueError) as error:
                raise ValueError(f"Invalid manifest: {path}") from error
            if not isinstance(manifest, dict) or not manifest.get("name"):
                raise ValueError(f"Missing module name: {path}")
            if not manifest.get("installable", True):
                continue
            if not str(manifest.get("version", "")).startswith("20.0."):
                raise ValueError(f"Expected an Odoo 20.0 version: {path}")
            modules[name] = (group, manifest)
    if not modules:
        raise ValueError("No installable modules found")
    return modules


def enterprise_modules(modules):
    required = set(ENTERPRISE_DEPS)
    while True:
        additions = {
            name
            for name, (_, manifest) in modules.items()
            if name not in required
            and required.intersection(manifest.get("depends", []))
        }
        if not additions:
            return required.intersection(modules)
        required.update(additions)


def render_card(name, group, manifest, copy, topic, edition):
    title = copy.get("title") or manifest["name"]
    summary = (manifest.get("summary") or "").strip()
    intro = copy.get("intro") or summary or manifest.get("category") or manifest["name"]
    fields = {
        "Nombre técnico": name,
        "Nombre en Odoo": manifest["name"],
        "Nombre anterior": copy.get("previous"),
        "Resumen de Odoo": summary
        if summary not in (intro, manifest["name"])
        else None,
        "Versión": manifest["version"],
        "Edición mínima": edition,
        "Autoría": re.sub(r",\s*", ", ", manifest.get("author", "")),
        "Procedencia": copy.get("credit"),
        "Dependencias": ", ".join(manifest.get("depends", [])),
        "Licencia": manifest.get("license", "LGPL-3"),
    }
    for key, label in (("python", "Python"), ("bin", "Ejecutables")):
        fields[label] = ", ".join(
            manifest.get("external_dependencies", {}).get(key, [])
        )
    rows = "\n".join(
        f"      <dt>{label}</dt><dd>{escape(value)}</dd>"
        for label, value in fields.items()
        if value
    )
    return f"""<details id="{name}" data-topic="{escape(topic)}">
  <summary>
    <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
         stroke-linejoin="round" stroke-linecap="round" stroke-width="1.8">
      <path d="{escape(copy.get("icon", DEFAULT_ICON))}" />
    </svg><span>{escape(topic)}</span>
    <h4>{escape(title)}</h4>
    <p>{escape(intro)}</p>
    <b>Detalles técnicos</b>
  </summary>
  <div>
    {escape(copy.get("note", ""))}
    <dl>
{rows}
    </dl>
    <a href="{SOURCE}/{GROUPS[group][0]}/{name}">Ver código en GitHub ↗</a>
  </div>
</details>"""


def render(root=ROOT):
    modules = read_modules(root)
    enterprise = enterprise_modules(modules)
    editorial = json.loads((SITE / "editorial.json").read_text(encoding="utf-8"))
    topics = set()
    cards = {group: [] for group in GROUPS}
    # Keep curated order, then append newly discovered modules alphabetically.
    for name in [*editorial, *sorted(modules.keys() - editorial.keys())]:
        if name not in modules:
            continue
        group, manifest = modules[name]
        copy = editorial.get(name, {})
        topic = copy.get("topic") or manifest.get("category") or "Otros"
        topics.add(topic)
        edition = "Enterprise" if name in enterprise else "Community"
        cards[group].append(render_card(name, group, manifest, copy, topic, edition))

    sections = []
    for group, (_, heading, description) in GROUPS.items():
        content = indent("\n".join(cards[group]), "    ")
        sections.append(f"""<section class="family" id="{group}">
  <h3>{heading} <small>{len(cards[group])}</small></h3>
  <p>{description}</p>
  <div class="grid">
{content}
  </div>
</section>""")
    options = "\n".join(f"<option>{escape(topic)}</option>" for topic in sorted(topics))
    template = Template((SITE / "index.template.html").read_text(encoding="utf-8"))
    return template.substitute(
        total=len(modules),
        community=len(modules) - len(enterprise),
        options=indent(options, " " * 16),
        sections=indent("\n".join(sections), " " * 8),
        **{key: len(items) for key, items in cards.items()},
    )


if __name__ == "__main__":
    html = render()
    target = SITE / "dist/index.html"
    if target.is_symlink() or target.parent.is_symlink():
        raise ValueError(f"Unexpected symlink: {target}")
    target.write_text(html, encoding="utf-8")
    print(f"Generated {html.count('<details ')} module cards")
