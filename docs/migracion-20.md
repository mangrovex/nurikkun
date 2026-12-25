# Migración de Nurikkun a Odoo 20.0

## Alcance

Añade a `addons_path` las tres rutas del proyecto para probar juntos los [diez módulos ISP](../addons/README.md), los [ocho de FE-CR](../third_party/l10n_cr/README.md) y los [cuatro de OCA](../third_party/oca/README.md). ONVO Tarjetas requiere el cliente de API. Sigue el [procedimiento de renombrado](renombrado.md) antes de iniciar Odoo. Se mantienen las licencias de cada módulo.

La validación usa Community `2974990a3`, Enterprise `8d523b9cb` y PostgreSQL 18. Las pruebas de actualización parten de una instalación de Odoo 20. Una base de Odoo 17 requiere el proceso de actualización de Odoo y una prueba sobre una copia, con respaldo de base y filestore. No se debe abrir una base 17 directamente con el servidor 20.

## Configuración y cambios que afectan a la operación

- **Servicio de campo.** Odoo 20 usa `planning_field_service`. Equipos y materiales permanecen en Proyectos y las instalaciones usan `project.task`. No se convierten tareas en turnos de Planificación. Verifica los vínculos entre las tareas existentes y `isp_subscription_id`, el proyecto ISP por compañía y el almacén. El pago de la factura de una suscripción ISP crea la tarea una sola vez.
- **SmartOLT.** Rota la clave histórica y configura la URL HTTPS y la nueva clave en cada compañía. Los administradores pueden autorizar nuevas ONU desde el asistente SmartOLT. La tarea activa una ONU ya registrada tras comprobar su número de serie. El identificador externo se configura en la suscripción. Trapemn requiere HTTPS y token propio por compañía.
- **GTI.** Revisa el diario GTI, sus cuentas de cobros pendientes, la moneda CRC y el grupo GTI del usuario de integración. El grupo no concede permisos contables por sí mismo. La consulta de deuda y el cobro exigen facturas publicadas con `state_tributacion = aceptado` cuando se instala esa extensión. Si falta, se bloquean por defecto. Solo si la compañía acepta usar el estado contable como criterio, el parámetro `l10n_cr_gti_collection.accept_posted_<id_de_compañía>` con valor `True` habilita esa alternativa. El periodo usa el mes de la factura si falta `mensualidad`. Se emplea el asistente nativo para cobrar y se limita la reversión al pago GTI identificado por factura, banco y agencia.
- **ONVO.** Sigue la [guía de Checkout y SINPE](onvo.md). Configura las llaves y valida el proveedor antes de publicar. El cron de cargos automáticos se entrega inactivo. Comprueba las autorizaciones de los tokens antes de habilitarlo. La cola de Odoo procesa los resultados y verifica importe y moneda. Las pruebas locales no certifican el flujo web ni los servicios del proveedor.
- **SNGCR.** Revisa el proveedor, la clave y el dispositivo de la cuenta IAP de SMS. El envío estándar sigue disponible. El módulo `erabu_iap` define el selector de proveedor. La actualización de SNGCR convierte la clave anterior `iap` en `odoo` y conserva `sms_sngcr`.
- **Dependencias anteriores.** El proyecto no incluye los módulos históricos de contratos ni secuencia incremental. Antes de retirar sus instalaciones revisa los datos dependientes y conserva el respaldo. La secuencia de equipos se almacena en el mismo campo `sequence`.

## Reproducir las pruebas

Sigue los pasos de [instalación](../README.md#instalación-nueva) y ejecuta [el lanzador](../README.md#pruebas) con una base nueva por edición. Usa PostgreSQL de laboratorio y un filestore aislado. El intérprete predeterminado es `$ODOO_ROOT/.venv/bin/python`. Puedes cambiarlo con `PYTHON` y elegir el puerto local con `TEST_PORT`.

El lanzador instala sin datos de demostración, verifica los módulos, los actualiza y vuelve a verificarlos. En Community excluye `project_isp_equipment` y `sale_subscription_isp_plan`, que dependen de Enterprise. Revisa los dos resúmenes de pruebas y los avisos de pruebas omitidas. La base queda disponible para inspección.

## Validación anterior a la modularización de ONVO (25 de diciembre de 2026)

Cada módulo se instaló por separado en una base limpia con sus dependencias. Se probaron seis en Community y dos en Enterprise (`project_isp_equipment` y `sale_subscription_isp_plan`). Los ocho quedaron en estado `installed` al instalarlos juntos en Enterprise.

En otra base de Odoo 20 se actualizaron `sms_sngcr` y `payment_onvopaycard` a `sms_sngcr_gateway` y `payment_onvo_pay_card` con el script de renombrado y la instalación de `erabu_iap`. Se verificó que una cuenta SMS de prueba conservó sus datos de identificación y pasó de `iap` a `odoo`.

La instalación conjunta con Enterprise ejecutó 20 pruebas, incluidas 18 del proyecto. La actualización ejecutó las 18 del proyecto. Ambos ciclos finalizaron sin fallos ni errores. Al repetir el script sobre una base ya instalada, la fase de instalación puede ejecutar cero pruebas. En ese caso comprueba el resultado de la actualización.

Se probaron tareas y entregas, cálculo de planes, cobro y reversión GTI, respuesta HTTP sin credenciales, procesamiento y rechazo por importe en ONVO, acceso restringido a la clave SmartOLT, peticiones simuladas y lotes SMS. No se usaron datos históricos, pasarelas reales ni una base de producción. El intérprete local fue Python 3.15 y el servidor recomienda 3.14.

## Validación con ONVO modular (25 de diciembre de 2026)

En Odoo 20 Community se instalaron los tres módulos ONVO en una base limpia con 16 pruebas y se actualizaron con 14 pruebas al cargar español. En Enterprise, el conjunto de diez módulos pasó 31 pruebas de instalación y 29 de actualización. Todos los ciclos terminaron sin fallos ni errores. Los recuentos incluyen pruebas de dependencias y casos repetidos entre ciclos.

Se verificaron la redirección, los importes, la moneda, el entorno, la expiración, la firma HTTP, los eventos repetidos, la confirmación incierta de cargos y la restricción de SINPE a CRC. La API de ONVO se simuló. En una base adicional se comprobó el cambio de formulario al actualizar desde 20.0.1.0.0. La copia de partida usó la ruta actual del ícono para poder instalarse.
