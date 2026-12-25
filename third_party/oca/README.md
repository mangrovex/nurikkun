# Informes de OCA para Odoo 20

Estas copias conservan los créditos, las licencias y la documentación de
origen de OCA. Las referencias a 19.0 del informe financiero corresponden
a su versión de origen. La adaptación a 20.0 se mantiene en Nurikkun.

| Módulo | Origen | Licencia |
| --- | --- | --- |
| account_financial_report | [account-financial-reporting](https://github.com/OCA/account-financial-reporting/tree/19.0/account_financial_report) | AGPL-3 |
| date_range | [server-ux](https://github.com/OCA/server-ux) | LGPL-3 |
| report_xlsx | [reporting-engine](https://github.com/OCA/reporting-engine) | AGPL-3 |
| report_xlsx_helper | [reporting-engine](https://github.com/OCA/reporting-engine) | AGPL-3 |

## Instalación

Desde la raíz del proyecto, usa el entorno virtual de Odoo 20 y define
`ODOO_ROOT` y `DB`. Añade `third_party/oca` a las rutas existentes. Para
Enterprise conserva también la ruta de sus módulos.

```sh
python -m pip install -r "$ODOO_ROOT/requirements.txt" -r requirements.txt
python -m pip install -r third_party/requirements.txt
export MODULES=date_range,report_xlsx,report_xlsx_helper,account_financial_report
export ADDONS="$ODOO_ROOT/addons,$PWD/third_party/oca,$PWD/third_party/l10n_cr,$PWD/addons"
python "$ODOO_ROOT/odoo-bin" -d "$DB" --addons-path="$ADDONS" -i "$MODULES" --stop-after-init
```

El segundo paso instala los requisitos de terceros, incluidos los de FE-CR.
Se ejecuta por separado porque CABYS requiere una versión de openpyxl
posterior a la fijada en el entorno base. Los cuatro módulos de OCA pueden
instalarse sin los módulos de FE-CR. Para usarlos por separado bastan las
dependencias de Odoo 20, incluidos XlsxWriter y openpyxl.

## Actualización y pruebas

Tras respaldar la base y el filestore, sustituye `-i` por `-u` para
actualizar módulos instalados en Odoo 20. En una migración desde 19.0,
actualiza primero la base mediante el proceso de Odoo y comprueba las
cuentas padre en el plan contable de cada compañía. El balance obtiene
la jerarquía de `account.account.parent_id` y suma los movimientos de las
cuentas descendientes. Los prefijos por sí solos ya no definen los grupos.

Para repetir la validación utiliza una base desechable, Chrome y
`websocket-client` en el entorno de pruebas. Ejecuta la instalación y la
actualización con el siguiente filtro adicional en ambos comandos.

```sh
--test-tags=/date_range,/report_xlsx,/report_xlsx_helper,/account_financial_report
```
