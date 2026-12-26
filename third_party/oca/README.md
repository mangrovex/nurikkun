# Informes de OCA para Odoo 20

Estas copias conservan los créditos, las licencias y la documentación de
origen de OCA. Las referencias a 19.0 del [informe financiero](https://github.com/OCA/account-financial-reporting/tree/19.0/account_financial_report) corresponden
a su versión de origen. La adaptación a 20.0 se mantiene en Nurikkun.

## Catálogo de módulos

<!-- catalog:start -->

**4 módulos instalables**

| Módulo | Función | Versión | Licencia | Edición mínima | Origen |
| --- | --- | --- | --- | --- | --- |
| [`account_financial_report`](./account_financial_report/) | Consulta el libro mayor, los diarios, el balance de comprobación y las partidas abiertas. | 20.0.1.0.0 | AGPL-3 | Community | [account-financial-reporting](https://github.com/OCA/account-financial-reporting) |
| [`date_range`](./date_range/) | Define periodos reutilizables para filtrar registros e informes. | 20.0.1.0.1 | LGPL-3 | Community | [server-ux](https://github.com/OCA/server-ux) |
| [`report_xlsx`](./report_xlsx/) | Genera archivos XLSX desde las acciones de informe de Odoo. | 20.0.1.0.1 | AGPL-3 | Community | [reporting-engine](https://github.com/OCA/reporting-engine) |
| [`report_xlsx_helper`](./report_xlsx_helper/) | Reutiliza formatos, fórmulas y diseños de hojas de cálculo en informes personalizados. | 20.0.1.0.0 | AGPL-3 | Community | [reporting-engine](https://github.com/OCA/reporting-engine) |

Antes de ejecutar los comandos de esta guía, define la lista de módulos en la misma terminal.

```sh
export OCA_MODULES=account_financial_report,date_range,report_xlsx,report_xlsx_helper
export OCA_TEST_TAGS=/account_financial_report,/date_range,/report_xlsx,/report_xlsx_helper
```

<!-- catalog:end -->

## Instalación

Desde la raíz del proyecto, usa el entorno virtual de Odoo 20 y define
`ODOO_ROOT` y `DB`. Añade `third_party/oca` a las rutas existentes. Para
Enterprise conserva también la ruta de sus módulos.

```sh
python -m pip install -r "$ODOO_ROOT/requirements.txt" -r requirements.txt
python -m pip install -r third_party/requirements.txt
export ADDONS="$ODOO_ROOT/addons,$PWD/third_party/oca,$PWD/third_party/l10n_cr,$PWD/addons"
python "$ODOO_ROOT/odoo-bin" -d "$DB" --addons-path="$ADDONS" -i "$OCA_MODULES" --stop-after-init
```

El segundo paso instala los requisitos de terceros, incluidos los de FE-CR.
Se ejecuta por separado porque CABYS requiere una versión de openpyxl
posterior a la fijada en el entorno base. Los módulos de OCA pueden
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
--test-tags="$OCA_TEST_TAGS"
```
