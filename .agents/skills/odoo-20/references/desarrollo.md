# Desarrollo y actualización

Las rutas se refieren a la raíz de Community salvo las marcadas EE. Busca las firmas y los usos reales en el checkout activo.

## Arquitectura

- Revisa `__manifest__.py`, los dos niveles de `__init__.py`, las dependencias, el orden de los datos y las importaciones de pruebas. Declara directamente el módulo que provee cada modelo, grupo, vista y recurso usado. Conserva nombres técnicos e identificadores XML existentes salvo migración explícita.
- Si se exige CE y EE, mantén el núcleo instalable con CE sola. Separa las extensiones de pago en conectores con dependencias explícitas. Divide por aplicación cuando puedan instalarse independientemente. Evita referencias XML y campos relacionados de EE en el núcleo.
- En EE localiza `quality.check` en `quality/models/quality.py` y sus extensiones en `quality_control/models/quality.py`. Revisa `documents/models/documents_document.py` para `documents.document` y `sign/models/sign_request.py` para `sign.request`. Verifica estado, compañía, permisos y pertenencia del objeto antes de vincularlo. Vincular, compartir, firmar y enviar requieren validaciones independientes.

## Python, vistas y cliente

- En `odoo/orm/models.py` revisa la cadena de herencia y el comportamiento por lotes. Conserva los valores de retorno de super, usa `@api.model_create_multi` en altas múltiples y evita consultas por registro. Comprueba la firma de `_read_group` antes de agregar datos.
- Usa dependencias completas de campos calculados, incluyendo relaciones. Revisa recomputación, inversa y permisos. Para relaciones usa `fields.Command` y para filtros compuestos `fields.Domain`. Contrasta con `odoo/orm/commands.py` y `domains.py`. Evalúa `models.Constraint` e índices en `odoo/orm/table_objects.py` tras revisar los datos históricos.
- Localiza la vista padre y el XML efectivo. Usa anclas estables y expresiones de modificadores compatibles con esta serie. Comprueba que los campos necesarios estén disponibles para cada grupo. Valida la vista resuelta con usuarios reales del laboratorio.
- En OWL sigue el registro de `addons/web/static/src/core/registry.js` y `useService` en `utils/hooks.js` bajo el mismo directorio. Comprueba el paquete de assets, las plantillas, la traducción y el comportamiento al desmontar. Prueba el flujo en navegador cuando cambie la interfaz.
- Para tareas periódicas procesa lotes acotados por compañía y prueba la repetición sin duplicar efectos. Revisa el usuario efectivo y el destinatario autorizado.

## Actualizaciones

Comprueba la versión instalada y la de destino. Revisa `odoo/modules/migration.py` y usa las fases pre, post o end según cuándo estén disponibles el esquema y los datos. Ensaya la actualización con una copia sintética de la versión anterior. Comprueba registros marcados noupdate, identificadores, adjuntos y reglas heredadas. Al pasar de 19 a 20 traduce permisos y restricciones según su efecto combinado. Compara accesos por rol antes y después. Una actualización de addons dentro de 20 no demuestra una migración de versión mayor.
