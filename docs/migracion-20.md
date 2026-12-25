# Migración de Nurikkun a Odoo 20.0

## Alcance

Los [siete módulos](../addons/README.md) llevan la versión `20.0.1.0.0`. El único directorio del proyecto que se añade a `addons_path` es `addons/`. Los nombres históricos se conservan según MW-DEV-001 para mantener referencias y datos de instalación. Se mantienen las licencias de cada módulo.

La validación usa Community `2974990a3`, Enterprise `8d523b9cb` y PostgreSQL 18. Las pruebas de actualización parten de una instalación de Odoo 20. Una base de Odoo 17 requiere el proceso de actualización de Odoo y una prueba sobre una copia, con respaldo de base y filestore. No se debe abrir una base 17 directamente con el servidor 20.

## Configuración y cambios que afectan a la operación

- **Servicio de campo.** Odoo 20 usa `planning_field_service`. Equipos y materiales permanecen en Proyectos y las instalaciones usan `project.task`. No se convierten tareas en turnos de Planificación. Verifica los vínculos entre las tareas existentes y `isp_subscription_id`, el proyecto ISP por compañía y el almacén. El pago de la factura de una suscripción ISP crea la tarea una sola vez.
- **SmartOLT.** Rota la clave histórica y configura la URL HTTPS y la nueva clave en cada compañía. Los administradores pueden autorizar nuevas ONU desde el asistente SmartOLT. La tarea activa una ONU ya registrada tras comprobar su número de serie. El identificador externo se configura en la suscripción. Trapemn requiere HTTPS y token propio por compañía.
- **GTI.** Revisa el diario GTI, sus cuentas de cobros pendientes, la moneda CRC y el grupo GTI del usuario de integración. El grupo no concede permisos contables por sí mismo. La consulta de deuda y el cobro exigen facturas publicadas con `state_tributacion = aceptado` cuando se instala esa extensión. Si falta, se bloquean por defecto. Solo si la compañía acepta usar el estado contable como criterio, el parámetro `mw_gti_api.accept_posted_<id_de_compañía>` con valor `True` habilita esa alternativa. El periodo usa el mes de la factura si falta `mensualidad`. Se emplea el asistente nativo para cobrar y se limita la reversión al pago GTI identificado por factura, banco y agencia.
- **ONVO.** Configura las llaves y valida el proveedor antes de publicar. El cron de cargos automáticos se entrega inactivo. Comprueba las autorizaciones de los tokens antes de habilitarlo. La cola de Odoo procesa los resultados y verifica importe y moneda. Las pruebas locales no certifican el flujo web ni los servicios del proveedor.
- **SNGCR.** Revisa el proveedor, la clave y el dispositivo de la cuenta IAP de SMS. El envío estándar sigue disponible. Comprueba los datos al retirar `iap_alternative_provider`.
- **Dependencias anteriores.** El proyecto no incluye los módulos históricos de contratos, facturación electrónica ni secuencia incremental. Antes de retirar sus instalaciones revisa los datos dependientes y conserva el respaldo. La secuencia de equipos se almacena en el mismo campo `sequence`.

## Reproducir las pruebas

Define `ODOO_ROOT`, `ODOO_ENTERPRISE`, `ODOO_CONF` y `TEST_DB=scratch_nuri_20`. La configuración debe apuntar a PostgreSQL de laboratorio, con un filestore aislado. El intérprete predeterminado es `$ODOO_ROOT/.venv/bin/python`. Puedes cambiarlo mediante `PYTHON`. Instala las dependencias de pruebas de Odoo, incluida `freezegun`.

Ejecuta `scripts/test-odoo20.sh` desde el repositorio. Instala y actualiza con pruebas filtradas por módulo, sin datos de demostración. El script deja la base temporal disponible para inspección. Comprueba el resumen de ambos ciclos y que se ejecuten los casos de los siete módulos. Las llamadas a servicios externos se simulan.

## Resultado local del 25 de diciembre de 2026

La instalación limpia con Enterprise ejecutó 16 pruebas, incluidas 14 propias. La actualización ejecutó las 14 propias. Ambos ciclos finalizaron sin fallos ni errores. Al repetir el script sobre una base ya instalada, la fase de instalación puede ejecutar cero pruebas. En ese caso comprueba el resultado de la actualización.

Se probaron tareas y entregas, cálculo de planes, cobro y reversión GTI, respuesta HTTP sin credenciales, procesamiento y rechazo por importe en ONVO, acceso restringido a la clave SmartOLT, peticiones simuladas y lotes SMS. No se usaron datos históricos, pasarelas reales ni una base de producción. El intérprete local fue Python 3.15 y el servidor recomienda 3.14.
