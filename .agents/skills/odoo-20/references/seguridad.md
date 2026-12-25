# Ciberseguridad defensiva en Odoo 20

Identifica qué información se protege, quién puede verla o cambiarla y en qué compañía. Traza las entradas por ORM, RPC, controladores, correo, informes y tareas programadas que realmente intervienen.

## Permisos y aislamiento

Consulta `odoo/addons/base/models/ir_access.py` y `_access_domain` de `odoo/orm/models.py`. Para cada operación se unen los permisos de grupos aplicables y se intersectan las restricciones sin grupo. Una restricción sola no concede acceso. Un permiso de grupo amplio puede anular el efecto de otro permiso más limitado.

Ejemplo de `security/ir.access.csv` para un modelo sintético con compañía obligatoria. Sustituye nombres y carga primero el grupo. Esta política permite leer al grupo y restringe todas las operaciones a la compañía activa.

```csv
id,name,model_id,group_id/id,operation,domain
access_case_reader,Lectura,demo.case,demo.group_reader,r,
restrict_case_company,Compañía activa,demo.case,,crud,"[('company_id', '=', company_id)]"
```

- Comprueba la cabecera con `odoo/addons/base/security/ir.access.csv`. En el CSV c, r, u y d corresponden a create, read, write y unlink. En Python usa el nombre completo, por ejemplo `records.check_access("write")` sobre registros concretos. Un conjunto vacío solo verifica permisos generales del modelo.
- Distingue `company_id` de `company_ids`, que incluye todas las compañías activadas. Elige según la política funcional. Repite el control en líneas, tablas auxiliares, asistentes, informes y enlaces. Revisa `_check_company_auto` y `check_company=True` en relaciones compatibles para preservar la coherencia.
- Restringe campos sensibles con grupos. Revisa lecturas indirectas por campos relacionados, compute_sudo, exportación, búsquedas, nombres visibles, archivos binarios y agregaciones. Ocultar botones sirve para la presentación.

## Escritura y acciones

- Trata los argumentos de métodos públicos y el contexto como datos del cliente. Comprueba rol, operación, compañía, titularidad y transición antes de producir efectos. Para auxiliares internos usa métodos privados o `@api.private` según `get_public_method` y `odoo/orm/decorators.py`.
- Protege creación, modificación, copia, importación y comandos relacionales. Comprueba los valores efectivos tras incorporar los defaults. Revisa `_prepare_create_values` para invariantes que deban cumplirse antes de insertar. Verifica la ausencia de un campo obligatorio aunque no aparezca en los valores enviados.
- Prefiere ORM y dominios estructurados. Parametriza SQL si resulta imprescindible y revisa permisos, caché y recomputación. Evita elevar privilegios para saltar restricciones. No aceptes del cliente dominios arbitrarios, compañías, estados internos ni diccionarios completos de escritura.

## Portal, web y confidencialidad

- Revisa `odoo/http/routing_map.py` y `dispatcher.py`. Define autenticación y métodos explícitos. Para formularios con sesión usa POST y conserva CSRF. HTTP lo habilita por defecto y JSON-RPC lo deshabilita por defecto. Evalúa el mecanismo de autenticación y la protección contra solicitudes cruzadas de cada ruta. Para bearer define el ámbito mínimo con `bearer_scope` y comprueba el comportamiento con sesión.
- Verifica la autorización sobre el documento solicitado en cada lectura, envío y descarga. Limita tamaño, tipo y contenido de archivos, escapa texto y conserva la privacidad de adjuntos. Examina `ir_binary.py` e `ir_attachment.py` de base, incluidos enlaces históricos y tokens revocados.
- Revisa seguidores, notificaciones, correos en cola y destinatarios antes de modificar la confidencialidad. Evita datos privados en trazas, enlaces, mensajes y excepciones. En Documents comprueba el alcance de compartición. En Sign distingue cuenta autenticada, proveedor de identidad y evidencia de entrega.
- En una reversión ensaya la restauración aislada. Antes de abrir el servicio revisa cuentas privilegiadas, permisos anteriores, accesos públicos, colas y automatizaciones. Documenta residuos y efectos externos irreversibles.
