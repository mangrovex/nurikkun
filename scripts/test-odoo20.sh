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

modules=()
for directory in "${paths[@]}"; do
    for manifest in "$directory"/*/__manifest__.py; do
        [[ -f $manifest ]] || { echo "Sin módulos en $directory" >&2; exit 1; }
        path=${manifest%/*}
        name=${path##*/}
        case "$edition/$name" in
            community/sale_subscription_isp_plan|community/project_isp_equipment) continue ;;
        esac
        version=$("$python_bin" -c 'import ast, sys
from pathlib import Path
print(ast.literal_eval(Path(sys.argv[1]).read_text())["version"])' "$manifest")
        if [[ $version != 20.0.* ]]; then
            echo "Versión incompatible en $manifest ($version)" >&2
            exit 1
        fi
        modules+=("$name")
    done
done

names="${modules[*]}"
args=(-c "$ODOO_CONF" -d "$TEST_DB" "--addons-path=$addons_path")
test_args=(--without-demo --stop-after-init --max-cron-threads=0
    --http-interface=127.0.0.1 "--http-port=${TEST_PORT:-58549}" "--test-tags=/${names//,/,/}")

verify_modules() {
    # Odoo can skip unavailable modules without returning a failing exit code.
    NURI_PATHS="${paths[*]}" NURI_MODULES="$names" \
        "$python_bin" "$ODOO_ROOT/odoo-bin" shell "${args[@]}" --no-http <<'PY'
import os
from pathlib import Path
from odoo.modules.module import get_module_path

paths = [Path(p) for p in os.environ["NURI_PATHS"].split(",")]
names = os.environ["NURI_MODULES"].split(",")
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
