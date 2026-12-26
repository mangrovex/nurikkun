# Localización de Costa Rica para Odoo 20

Adaptación de [FE-CR](https://github.com/OdooFeCR/FE-CR) para Nurikkun.
Conserva los nombres técnicos de la versión 18. Odoo aporta el módulo
contable oficial `l10n_cr`. Este directorio contiene sus extensiones.

## Catálogo de módulos

<!-- catalog:start -->

**8 módulos instalables**

| Módulo | Función | Versión | Licencia | Edición mínima |
| --- | --- | --- | --- | --- |
| [`cabys`](./cabys/) | Asigna a los productos y servicios los códigos tributarios que se usan en las facturas. | 20.0.1.0.0 | OPL-1 | Community |
| [`cr_electronic_invoice`](./cr_electronic_invoice/) | Genera comprobantes electrónicos y consulta su estado ante Hacienda. | 20.0.1.0.0 | AGPL-3 | Community |
| [`cr_electronic_invoice_install`](./cr_electronic_invoice_install/) | Instala en conjunto los componentes de facturación electrónica de Costa Rica. | 20.0.1.0.0 | AGPL-3 | Community |
| [`cr_electronic_invoice_pos`](./cr_electronic_invoice_pos/) | Emite tiquetes y facturas electrónicas desde el punto de venta de Odoo. | 20.0.1.0.0 | AGPL-3 | Community |
| [`cr_import_vendor_bills`](./cr_import_vendor_bills/) | Crea borradores a partir de comprobantes XML recibidos por correo. | 20.0.1.0.1 | AGPL-3 | Community |
| [`l10n_cr_country_codes`](./l10n_cr_country_codes/) | Organiza las direcciones por provincia, cantón, distrito y barrio. | 20.0.1.0.0 | AGPL-3 | Community |
| [`l10n_cr_hacienda_info_query`](./l10n_cr_hacienda_info_query/) | Consulta los datos fiscales de un cliente o proveedor mediante su identificación. | 20.0.1.0.0 | AGPL-3 | Community |
| [`res_currency_cr_adapter`](./res_currency_cr_adapter/) | Consulta los tipos de cambio de compra y venta del BCCR o de Hacienda. | 20.0.1.0.1 | AGPL-3 | Community |

Antes de ejecutar los comandos de esta guía, define la lista de módulos en la misma terminal.

```sh
export CR_MODULES=cabys,cr_electronic_invoice,cr_electronic_invoice_install,cr_electronic_invoice_pos,cr_import_vendor_bills,l10n_cr_country_codes,l10n_cr_hacienda_info_query,res_currency_cr_adapter
```

<!-- catalog:end -->

## Instalación

En el entorno virtual de Odoo, desde la raíz del proyecto, define
`ODOO_ROOT` con la ruta al código de Odoo 20 y `DB` con la base de pruebas.
Comprueba que el catálogo `cabys` para 20.0 esté disponible en la ruta de
complementos y que cuentes con la licencia correspondiente.

```sh
python -m pip install -r "$ODOO_ROOT/requirements.txt"
python -m pip install -r third_party/l10n_cr/requirements.txt
export CR_PATH="$ODOO_ROOT/addons,$PWD/third_party/l10n_cr,$PWD/addons"
python "$ODOO_ROOT/odoo-bin" -d "$DB" --addons-path="$CR_PATH" --stop-after-init -i cr_electronic_invoice_install
```

Conserva también las rutas de Enterprise y otros módulos de tu instancia.
El instalador incluye sus dependencias de facturación electrónica sin
exigir los informes opcionales de OCA.

Para punto de venta instala además `cr_electronic_invoice_pos`. El servidor
asigna el consecutivo fiscal al contabilizar. Revisa los diarios, las
secuencias, el cliente predeterminado y la correspondencia de medios de pago.

## Actualización y comprobación

Haz una copia de la base y del filestore. Para pasar desde 18.0, migra
primero la base con el proceso de actualización de Odoo. El siguiente
comando actualiza los módulos ya instalados en una copia de Odoo 20.
Ajusta `CR_MODULES` a tu instalación y omite el punto de venta si no lo utilizas.

```sh
python "$ODOO_ROOT/odoo-bin" -d "$DB" --addons-path="$CR_PATH" --stop-after-init \
  -u "$CR_MODULES"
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
