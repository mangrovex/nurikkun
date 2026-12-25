#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
: "${ODOO_ROOT:?Ruta del repositorio Community 20.0}"
: "${ODOO_ENTERPRISE:?Ruta de Enterprise 20.0}"
: "${ODOO_CONF:?Configuración de la instancia de pruebas}"
: "${TEST_DB:?Base temporal con prefijo scratch_nuri}"
[[ $TEST_DB =~ ^scratch_nuri[a-zA-Z0-9_]*$ ]] || exit 2
python_bin=${PYTHON:-"$ODOO_ROOT/.venv/bin/python"}
modules=()
tags=()
for manifest in "$root"/addons/*/__manifest__.py; do
    path=${manifest%/*}
    version=$("$python_bin" -c 'import ast, sys
from pathlib import Path
print(ast.literal_eval(Path(sys.argv[1]).read_text())["version"])' "$manifest")
    if [[ $version != 20.0.* ]]; then
        echo "Versión incompatible en $manifest ($version)" >&2
        exit 1
    fi
    modules+=("${path##*/}")
    tags+=("/${path##*/}")
done
(( ${#modules[@]} > 0 )) || exit 2
IFS=,
args=("$ODOO_ROOT/odoo-bin" -c "$ODOO_CONF" -d "$TEST_DB"
    "--addons-path=$ODOO_ENTERPRISE,$ODOO_ROOT/addons,$root/addons"
    --without-demo --stop-after-init --max-cron-threads=0
    --http-interface=127.0.0.1 "--http-port=${TEST_PORT:-58549}" "--test-tags=${tags[*]}")
"$python_bin" "${args[@]}" -i "web_enterprise,${modules[*]}"
"$python_bin" "${args[@]}" -u "${modules[*]}"
