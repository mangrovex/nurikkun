#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
: "${ODOO_ROOT:?Ruta del repositorio Community 20.0}"
: "${ODOO_CONF:?Configuración de la instancia de pruebas}"
: "${TEST_DB:?Base temporal con prefijo scratch_nuri}"
[[ $TEST_DB =~ ^scratch_nuri[a-zA-Z0-9_]*$ ]] || exit 2
python_bin=${PYTHON:-"$ODOO_ROOT/.venv/bin/python"}
edition=${ODOO_EDITION:-enterprise}
paths=("$root/addons" "$root/third_party/l10n_cr" "$root/third_party/oca")
IFS=,
addons_path="$ODOO_ROOT/addons,${paths[*]}"
preinstall=""
case "$edition" in
    enterprise)
        : "${ODOO_ENTERPRISE:?Ruta de Enterprise 20.0}"
        addons_path="$ODOO_ENTERPRISE,$addons_path"
        preinstall=web_enterprise,
        ;;
    community) ;;
    *) echo "Edición desconocida: $edition" >&2; exit 2 ;;
esac

# Share the catalog's installability and transitive Enterprise dependency rules.
names=$("$python_bin" - "$root/sites/nurikkun-cr" "$edition" <<'PYTHON'
import sys
sys.path.insert(0, sys.argv[1])
from generate import ROOT, GROUPS, enterprise_modules, read_modules

modules = read_modules(ROOT)
missing = set(GROUPS) - {group for group, _ in modules.values()}
if missing:
    raise SystemExit(f"Sin módulos instalables en {sorted(missing)}")
excluded = enterprise_modules(modules) if sys.argv[2] == "community" else set()
print(",".join(sorted(set(modules) - excluded)))
PYTHON
)
[[ -n $names ]] || { echo "Sin módulos para $edition" >&2; exit 1; }
args=(-c "$ODOO_CONF" -d "$TEST_DB" "--addons-path=$addons_path")
test_args=(--without-demo --stop-after-init --max-cron-threads=0
    --http-interface=127.0.0.1 "--http-port=${TEST_PORT:-58549}" "--test-tags=/${names//,/,/}")

verify_modules() {
    # Odoo can skip unavailable modules without returning a failing exit code.
    NURI_PATHS="${paths[*]}" NURI_MODULES="$names" NURI_EDITION="$edition" \
        "$python_bin" "$ODOO_ROOT/odoo-bin" shell "${args[@]}" --no-http <<'PY'
import os
from pathlib import Path
from odoo import release
from odoo.modules.module import get_module_path

paths = [Path(p) for p in os.environ["NURI_PATHS"].split(",")]
names = os.environ["NURI_MODULES"].split(",")
if release.version_info[:2] != (20, 0):
    raise SystemExit(f"Versión de Odoo incorrecta: {release.version}")
enterprise = env["ir.module.module"].search_count([("name", "=", "web_enterprise"), ("state", "=", "installed")])
if bool(enterprise) != (os.environ["NURI_EDITION"] == "enterprise"):
    raise SystemExit("La edición instalada no corresponde a la solicitada")
records = env["ir.module.module"].search([("name", "in", names)])
installed = {m.name: m for m in records if m.state == "installed"}
for name in names:
    module = installed.get(name)
    if not module or module.latest_version != module.installed_version:
        raise SystemExit(f"Módulo ausente o desactualizado: {name}")
    expected = [p / name for p in paths if (p / name / "__manifest__.py").is_file()]
    if len(expected) != 1 or not expected[0].samefile(get_module_path(name)):
        raise SystemExit(f"Ruta de módulo incorrecta o duplicada: {name}")
print(f"{len(names)} módulos verificados en {env.cr.dbname}")
PY
}

echo "Odoo 20 $edition ($TEST_DB): $names"
"$python_bin" "$ODOO_ROOT/odoo-bin" "${args[@]}" "${test_args[@]}" -i "$preinstall$names"
verify_modules
"$python_bin" "$ODOO_ROOT/odoo-bin" "${args[@]}" "${test_args[@]}" -u "$names"
verify_modules
