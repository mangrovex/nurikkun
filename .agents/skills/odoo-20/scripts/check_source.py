"""Inspect a local Odoo tree without importing Odoo or touching the database."""
import argparse
import csv
from pathlib import Path
import re
import subprocess
import sys


CE = {
    'odoo/release.py': [r'^version_info\s*=\s*\(20,\s*0,'],
    'odoo/orm/models.py': [
        r'return Domain\.OR\(permissions\) & Domain\.AND\(restrictions\)',
        'def check_access\\(', 'def _prepare_create_values\\(', 'def get_public_method\\(', 'def _check_company\\('],
    'odoo/orm/decorators.py': ['def private', 'def model_create_multi'],
    'odoo/orm/table_objects.py': ['class Constraint', 'class Index'],
    'odoo/orm/domains.py': ['class Domain:'],
    'odoo/orm/commands.py': ['class Command'],
    'odoo/addons/base/models/ir_access.py': [
        r"""_name\s*=\s*['"]ir\.access['"]""", 'def _compute_kind', 'def _eval_context', r'Domain\.OR\('],
    'odoo/addons/base/models/ir_attachment.py': ['def _can_return_content'],
    'odoo/addons/base/models/ir_binary.py': ['def _find_record', 'def _get_stream_from'],
    'odoo/http/routing_map.py': ['def route\\(', 'bearer_scope', 'jsonrpc'],
    'odoo/http/dispatcher.py': [r"""routing\.get\(['"]csrf['"],\s*True\)"""],
    'odoo/modules/migration.py': ['def migrate_module'],
    'odoo/tests/common.py': ['class TransactionCase', 'class HttpCase', 'def new_test_user'],
    'addons/web/static/src/core/registry.js': ['export const registry'],
    'addons/web/static/src/core/utils/hooks.js': ['function useService'],
}
EE = {'web_enterprise/__manifest__.py': ['Web Enterprise']}
CONNECTORS = {
    'quality_control/models/quality.py': [r'''_inherit\s*=\s*['"]quality\.check['"]'''],
    'quality/models/quality.py': [r"""_name\s*=\s*['"]quality\.check['"]"""],
    'documents/models/documents_document.py': [r"""_name\s*=\s*['"]documents\.document['"]"""],
    'sign/models/sign_request.py': [r"""_name\s*=\s*['"]sign\.request['"]"""],
}


def inspect(label, root, checks):
    errors = []
    if not root.is_dir():
        return [f'{label} · directorio ausente']

    def git(*args):
        try:
            return subprocess.run(['git', '-C', str(root), *args], check=True,
                                  capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ''

    top = git('rev-parse', '--show-toplevel')
    branch = git('branch', '--show-current') if top and Path(top).resolve() == root.resolve() else ''
    print(label, branch or 'rama sin confirmar', git('rev-parse', '--short', 'HEAD') if top else '')
    if re.fullmatch(r'(?:saas-)?\d+\.\d+', branch) and branch != '20.0':
        errors.append(f'{label} · rama incompatible {branch}')
    if label == 'EE' and branch != '20.0':
        print('EE · verificar manualmente la revisión de Enterprise y el servidor 20.0+e')
    for path, patterns in checks.items():
        try:
            source = (root / path).read_text(encoding='utf-8')
        except (OSError, UnicodeError):
            errors.append(f'{label} · revisar ruta {path}')
            continue
        for pattern in patterns:
            match = re.search(pattern, source, re.MULTILINE)
            if match:
                print(f'{label} {path}:{source.count(chr(10), 0, match.start()) + 1} {match.group()}')
            else:
                errors.append(f'{label} · revisar {path} {pattern}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ce', type=Path, required=True, help='Directorio que contiene odoo-bin')
    parser.add_argument('--ee', type=Path, help='Directorio que contiene web_enterprise')
    parser.add_argument('--connectors', action='store_true', help='Comprobar Quality, Documents y Sign')
    args = parser.parse_args()
    if args.connectors and not args.ee:
        parser.error('--connectors requiere --ee')
    errors = inspect('CE', args.ce, CE)
    path = 'odoo/addons/base/security/ir.access.csv'
    try:
        with (args.ce / path).open(encoding='utf-8-sig', newline='') as handle:
            if next(csv.reader(handle), []) != ['id', 'name', 'model_id', 'group_id/id', 'operation', 'domain']:
                errors.append('Cambió la cabecera de ' + path)
            else:
                print('CE ' + path + ':1')
    except (OSError, UnicodeError, csv.Error):
        errors.append('Revisar ' + path)
    if args.ee:
        errors.extend(inspect('EE', args.ee, {**EE, **(CONNECTORS if args.connectors else {})}))
    for error in errors:
        print(error, file=sys.stderr)
    print('Revisar diferencias' if errors else 'Referencias localizadas', '· sin validar ejecución ni permisos')
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
