# Nurikkun · Renombrado de módulos en Odoo 20

Las seis [contribuciones para la localización de Costa Rica](https://mangrovex.github.io/nurikkun) declaran a `mangrovex` como autor y mantienen a Manexware como responsable de mantenimiento. Se conservan licencias y créditos históricos. Las carpetas de FacturaOdooCR.com y Akretion/OCA también cambiaron de nombre. Conservan sus autores y licencias.

| Nombre anterior | Nombre técnico en Odoo 20 | Nombre visible |
| --- | --- | --- |
| `payment_onvopaycard` | `payment_onvo_pay_card` | ONVO PAY - Tarjetas (Costa Rica) |
| `iap_alternative_provider` | `erabu_iap` | IAP Alternative Provider |
| `mw_gti_api` | `l10n_cr_gti_collection` | Costa Rica · Cobros GTI |
| `smartolt_connector` | `connector_smartolt` | SmartOLT · Gestión de redes ópticas |
| `trapemn_connector` | `connector_trapemn` | Trapemn · Gestión de clientes |
| `sale_subscription_isp` | `sale_subscription_isp_plan` | Suscripciones · Planes de internet |
| `industry_fsm_equipment` | `project_isp_equipment` | Instalaciones · Equipos de internet |
| `sms_sngcr` | `sms_sngcr_gateway` | Costa Rica · SMS con SNGCR |

Los nombres identifican el dominio funcional y la integración o especialización. GTI se agrupa bajo la localización costarricense por su manejo de cobros en CRC. Los conectores generales mantienen nombres independientes del país.

## Base de datos existente

El [script SQL](../scripts/rename-addons-20.sql) es para bases ya actualizadas a Odoo 20 con los nombres anteriores. Omite este paso en instalaciones nuevas. Si partes de Odoo 17, prepara primero la [migración de versión](migracion-20.md).

1. Ensaya en una copia. Detén Odoo y los procesos que escriben en la base. Respalda PostgreSQL con `pg_dump -Fc`, el filestore y el código anterior. Comprueba que el respaldo se pueda restaurar.
2. Revisa referencias en aplicaciones externas, automatizaciones, integraciones y personalizaciones de Studio. Sustituye los prefijos XML de la tabla y conserva la parte posterior al punto. La clave de selección `sms_sngcr` y los campos de las cuentas IAP se mantienen.
3. Antes de iniciar Odoo o actualizar la lista de aplicaciones, ejecuta el SQL en la base correcta. Usa el directorio `addons/` del nuevo código sin las carpetas antiguas. No desinstales los módulos anteriores.
4. Actualiza solo los módulos instalados en esa base. Para una instalación con los seis módulos propios y ONVO, usa estos comandos desde la raíz del proyecto, con las variables de entorno apuntando a tu copia.

```bash
psql -X -v ON_ERROR_STOP=1 -d "$DB" -f scripts/rename-addons-20.sql &&
"$PYTHON" "$ODOO_ROOT/odoo-bin" -c "$CONF" -d "$DB" --stop-after-init --no-http --max-cron-threads=0 \
  -i erabu_iap,payment_onvo_pay_api -u payment_onvo_pay_card,l10n_cr_gti_collection,connector_smartolt,connector_trapemn,sale_subscription_isp_plan,project_isp_equipment,sms_sngcr_gateway
```

5. Comprueba las versiones, permisos, vistas y menús, la configuración por compañía y las referencias externas. El parámetro de GTI usa el prefijo `l10n_cr_gti_collection.`. Reactiva los servicios cuando las verificaciones terminen. En caso de fallo, restaura la base, el filestore y el código del mismo respaldo.

La transacción conserva las claves primarias de módulos, dependencias y registros. Cambia los prefijos de identificadores XML, rutas, iconos y parámetros. Si ya existen ambos nombres, aborta para evitar fusionar instalaciones distintas. No reescribe texto libre de terceros.

## Verificación

En PostgreSQL 18 con Odoo 20 Enterprise se ejecutó el script dos veces sobre una base sintética. Los seis módulos conservaron sus IDs y los 281 identificadores XML apuntaron a los mismos modelos y registros. Pasaron 11 pruebas en actualización y 13 en instalación limpia, incluidas dos del núcleo. Para repetir las pruebas funcionales usa [el lanzador del proyecto](../scripts/test-odoo20.sh) con una base desechable.
