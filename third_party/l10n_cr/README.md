# Localización de Costa Rica para Odoo 20

Adaptación de [FE-CR](https://github.com/OdooFeCR/FE-CR) para Nurikkun.
Conserva los nombres técnicos de la versión 18. Odoo aporta el módulo
contable oficial `l10n_cr`. Este directorio contiene sus extensiones.

## Instalación

En el entorno virtual de Odoo, desde la raíz del proyecto, define
`ODOO_ROOT` con la ruta al código de Odoo 20 y `DB` con la base de pruebas.
Comprueba que el catálogo `cabys` para 20.0 esté disponible en la ruta de
complementos y que cuentes con la licencia correspondiente.

```sh
python -m pip install -r "$ODOO_ROOT/requirements.txt" -r third_party/l10n_cr/requirements.txt
export CR_PATH="$ODOO_ROOT/addons,$PWD/third_party/l10n_cr,$PWD/addons"
python "$ODOO_ROOT/odoo-bin" -d "$DB" --addons-path="$CR_PATH" --stop-after-init -i cr_electronic_invoice_install
```

Conserva también las rutas de Enterprise y otros módulos de tu instancia.
El instalador reúne siete módulos, incluido él mismo.

| Módulo | Función |
| --- | --- |
| cr_electronic_invoice_install | Instalación conjunta sin exigir informes opcionales de OCA |
| cr_electronic_invoice | Comprobantes, impuestos, XML y estados de Hacienda |
| cabys | Catálogo de bienes y servicios |
| cr_import_vendor_bills | Recepción de facturas de proveedores |
| l10n_cr_country_codes | Provincias, cantones, distritos y barrios |
| l10n_cr_hacienda_info_query | Consulta de identificación fiscal |
| res_currency_cr_adapter | Tipos de cambio de compra y venta |

Para punto de venta instala además `cr_electronic_invoice_pos`. El servidor
asigna el consecutivo fiscal al contabilizar. Revisa los diarios, las
secuencias, el cliente predeterminado y la correspondencia de medios de pago.

## Actualización y comprobación

Haz una copia de la base y del filestore. Para pasar desde 18.0, migra
primero la base con el proceso de actualización de Odoo. El siguiente
comando actualiza los módulos ya instalados en una copia de Odoo 20.
Omite el punto de venta si no lo utilizas.

```sh
python "$ODOO_ROOT/odoo-bin" -d "$DB" --addons-path="$CR_PATH" --stop-after-init \
  -u cabys,l10n_cr_country_codes,l10n_cr_hacienda_info_query,res_currency_cr_adapter,cr_electronic_invoice,cr_import_vendor_bills,cr_electronic_invoice_install,cr_electronic_invoice_pos
```

- Mantén deshabilitado el envío durante la migración. Revisa impuestos,
  grupos fiscales, actividades, códigos CABYS y consecutivos por compañía.
  La llave, el PIN y la contraseña se configuran con permisos de administración.
- Configura un buzón IMAP dedicado por compañía. El importador procesa XML
  y ZIP entrantes y crea borradores. Revisa duplicados, proveedor, impuestos
  y cuentas antes de contabilizar. Se retiró la captura de correo saliente.
- Si utilizas `l10n_cr_gti_collection`, comprueba que la factura con
  `state_tributacion` rechazado quede bloqueada y que una aceptada permita
  el cobro y su reversión.
- Antes de habilitar producción, valida firma, envío, respuesta y notas de
  crédito en el ambiente de pruebas de Hacienda con datos de tu empresa.

## Procedencia

Se conservan los autores y licencias de los manifiestos. Los módulos de
Singulary indican AGPL-3. [CABYS](https://github.com/odoocr/cabys), de
info@fakturacion.com, indica OPL-1. Agradecimientos a la comunidad Odoo CR,
Fabián Artavia, Rolando Quirós, José Artavia, Cristopher Morales, Factura
Sempai y FSS Solutions.
