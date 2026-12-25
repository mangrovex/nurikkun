---
name: odoo-20
description: Desarrollo, revisión, ciberseguridad defensiva, pruebas y migración de módulos para Odoo 20.0 Community (CE) y Enterprise (EE). Úsala para tareas de Odoo 20, incluidos ORM, ir.access, multicompañía, portal, OWL, actualización y conectores opcionales. Confirma la versión del destino antes de aplicar estas API.
---

# Odoo 20 Community y Enterprise

## Identificar el entorno

1. Lee las instrucciones del repositorio, su documentación y la política de seguridad. Si utiliza OpenSpec, distingue propuestas y especificaciones aprobadas. Vincula el cambio a sus requisitos, pruebas y evidencia según las reglas locales.
2. Localiza el intérprete del proyecto, el directorio de `odoo-bin`, los addons propios y, si corresponde, Enterprise. Obtén las rutas del lanzador, PyCharm o variables de entorno sin volcar configuraciones ni secretos. Confirma la serie en `odoo/release.py` y la revisión de cada repositorio. Un nombre de carpeta por sí solo es insuficiente.
3. Desde la carpeta de esta habilidad usa el [comprobador de fuentes](scripts/check_source.py). Solo lee archivos y metadatos Git locales. No importa Odoo ni se conecta a una base.

```bash
python3 scripts/check_source.py --ce "$ODOO_ROOT"
python3 scripts/check_source.py --ce "$ODOO_ROOT" --ee "$ODOO_ENTERPRISE"
```

Añade `--connectors` a la segunda orden para Quality, Documents y Sign. Cada coincidencia indica archivo y línea. Un código de salida 1 pide revisar las diferencias. Si la rama EE es personalizada o está desacoplada, confirma su procedencia y edición en ejecución. Si el destino es otra serie, usa su guía. En una migración desde 19 contrasta cada árbol por separado.

## Ejecutar la tarea

- Traza el modelo, método, campo, identificador XML o componente en la revisión efectiva y sus extensiones. Usa la [guía de implementación](references/desarrollo.md) para elegir el punto de extensión, las dependencias y la migración.
- Revisa la [guía de ciberseguridad](references/seguridad.md) al cambiar permisos, modelos, rutas, datos sensibles, informes, automatizaciones o integraciones. Incluye controles de servidor y pruebas negativas proporcionales al riesgo.
- Aplica el [plan de pruebas por edición](references/pruebas.md) al cambiar código. Para consultas de diagnóstico basta con inspeccionar las fuentes pertinentes. Respeta el alcance autorizado, usa entornos locales aislados y conserva los datos del usuario.
- Informa qué se verificó por inspección, qué se ejecutó en cada edición, qué quedó pendiente y cómo reproducirlo. Cita las rutas y líneas relevantes. Una coincidencia textual no certifica funcionamiento ni seguridad.
