# Pruebas por edición

Usa el lanzador del proyecto tras revisar sus destinos. Emplea datos sintéticos, una base y un filestore desechables por edición, puertos locales y servicios de salida simulados. Nunca uses credenciales, huellas o respaldos reales en ejemplos. Antes de ejecutar confirma la base de ensayo y la ausencia de envíos externos.

## Matriz del laboratorio

| Caso | CE | EE |
|---|---|---|
| Instalación limpia | Núcleo con rutas comunitarias | Mismo núcleo con Enterprise y web_enterprise |
| Actualización | Base sintética anterior con datos | Repetir con la misma línea base funcional |
| Conectores opcionales | Núcleo operable en su ausencia | Instalar solo los conectores bajo prueba y sus dependencias |
| Permisos y regresión | Roles y compañías equivalentes | Repetir también con los roles adicionales de EE |

Si falta un lanzador, consulta la ayuda del binario 20 local. Como base para una instalación en un entorno aislado ya configurado, define PYTHON, ODOO_ROOT, LAB_CONF, LAB_DB, LAB_PORT, ADDONS, INSTALL y TEST_TAGS. Usa rutas de addons conocidas y un filtro de pruebas por módulo como `/mi_modulo`. En EE incluye la ruta Enterprise antes de las comunitarias y web_enterprise en la instalación.

```bash
"$PYTHON" "$ODOO_ROOT/odoo-bin" server -c "$LAB_CONF" -d "$LAB_DB" \
  --addons-path="$ADDONS" --http-interface=127.0.0.1 --http-port="$LAB_PORT" \
  --max-cron-threads=0 -i "$INSTALL" --test-tags="$TEST_TAGS" --stop-after-init
```

En una copia de la línea base instalada usa `-u` con los módulos ya presentes. Conserva un control anterior y posterior de recuentos, estados, identificadores, relaciones y permisos. Repite la actualización para verificar idempotencia. Si hay reversión, restaura también el código y el filestore correspondientes.

Verifica dentro del entorno real de prueba la serie `odoo.release.series`, la versión `odoo.release.version`, el estado de web_enterprise en `ir.module.module` y su carga en el registro. Contrasta el sufijo +e con esa evidencia. Si hay contradicciones investiga la configuración antes de declarar la edición. La presencia del repositorio Enterprise por sí sola solo acredita disponibilidad de fuentes.

## Casos funcionales y negativos

Usa `TransactionCase`, `new_test_user` y `HttpCase` de `odoo/tests/common.py` según corresponda. Importa los casos desde tests/__init__.py y verifica en el registro que se ejecutaron por nombre.

1. Crea dos empresas, un responsable, un lector y un usuario ajeno. Incluye un usuario con ambas compañías habilitadas y cambia la activa. Usa `with_user` y un contexto de compañías explícito. Verifica primero que el usuario autorizado puede realizar la acción esperada.
2. Prueba búsquedas, lectura directa, creación, edición, borrado y acciones según la política. Comprueba denegación y ausencia de cambios secundarios, también en líneas, lotes mixtos y asignaciones por defecto.
3. Cuando haya portal, comprueba sesión legítima, sesión ajena, anónimo, enlace caducado, cancelación, reenvío y descarga. Verifica respuestas y efectos persistidos. Para integraciones usa buzón local y proveedores simulados e identifica claramente qué no se verificó fuera del laboratorio.
4. Registra edición, revisión, módulos, comando reproducible sin secretos, casos ejecutados, omitidos, fallos y errores. Una ejecución con cero casos queda pendiente. Diferencia la instalación limpia, actualización, navegador y migración entre versiones.
