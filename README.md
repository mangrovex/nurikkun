# Nurikkun · Odoo 20 para ISP en Costa Rica

[Nurikkun](https://mangrovex.github.io/nurikkun) reúne diez módulos mantenidos por mangrovex para proveedores de servicios de internet en Costa Rica. La rama `20.0` incluye integraciones de red, gestión de suscripciones y equipos, mensajería y cobros.

| Área | Módulos | Edición mínima |
| --- | --- | --- |
| Red y clientes | `connector_smartolt`, `connector_trapemn` | Community |
| SMS | `erabu_iap`, `sms_sngcr_gateway` | Community |
| Cobros GTI | `l10n_cr_gti_collection` | Community |
| Pagos ONVO | `payment_onvo_pay_api`, `payment_onvo_pay_card`, `payment_onvo_pay_sinpe` | Community |
| Planes e instalaciones | `sale_subscription_isp_plan`, `project_isp_equipment` | Enterprise |

Consulta el [catálogo de módulos](addons/README.md) y la [guía de ONVO](docs/onvo.md) para elegir qué instalar.

## Instalación nueva

1. Prepara Odoo 20 Community y PostgreSQL. Para instalar los diez módulos, añade también las fuentes de Enterprise 20. Define `ODOO_ROOT` como la ruta del repositorio Community y activa su entorno virtual.
2. Desde la raíz de Nurikkun, instala las dependencias de ambos repositorios en el mismo entorno.

   ```bash
   python -m pip install -r "$ODOO_ROOT/requirements.txt" -r requirements.txt
   ```

   El archivo de Nurikkun declara la dependencia directa de `requests`. Las versiones del resto de bibliotecas corresponden a la revisión de Odoo utilizada. Si tu despliegue usaba `requirements_sf.txt`, actualiza esa referencia.
3. Añade la ruta absoluta de `nurikkun/addons` a `addons_path` y conserva las rutas de Odoo. En Enterprise, coloca los módulos Enterprise antes de los de Community.
4. Reinicia Odoo, actualiza la lista de aplicaciones e instala los módulos elegidos. Para tarjetas instala `payment_onvo_pay_card`. Para incluir SINPE Móvil instala `payment_onvo_pay_sinpe`, que incorpora las dependencias de ONVO.

## Actualización de una base existente

Antes de desplegar, respalda la base, el filestore y el código anterior. Ensaya la [migración a Odoo 20](docs/migracion-20.md) y el [renombrado de módulos](docs/renombrado.md) en una copia. Comprueba si hay módulos históricos instalados y migra sus datos antes de retirar el código. Esto incluye los nombres anteriores `payment_onvopaycard` e `iap_alternative_provider`.

La facturación electrónica histórica se retiró de esta rama. Si GTI no encuentra el campo `state_tributacion`, la consulta de deuda queda bloqueada por defecto. Revisa el criterio de aceptación fiscal con la compañía antes de habilitar una alternativa.

## Pruebas

El [lanzador de pruebas](scripts/test-odoo20.sh) instala y actualiza los diez módulos en Enterprise. Usa una base desechable cuyo nombre empiece por `scratch_nuri`, un filestore aislado y una configuración de laboratorio. Define `ODOO_ROOT`, `ODOO_ENTERPRISE` y `ODOO_CONF` antes de ejecutar el comando desde la raíz del proyecto.

```bash
PYTHON="$(command -v python)" TEST_DB=scratch_nuri_20 bash scripts/test-odoo20.sh
```

## Licencias y créditos

El repositorio conserva la [licencia AGPL-3](LICENSE). Consulta la licencia de cada módulo en su `__manifest__.py`. El proyecto incluye módulos LGPL-3 y AGPL-3, así como el fork de tarjetas ONVO de FacturaOdooCR.com bajo OPL-1. El módulo `erabu_iap` deriva del trabajo de Akretion y OCA.

El proyecto original se basó en OdooCR, con aportes de Fabián Artavia, Rolando Quirós, José Artavia y Cristopher Morales.
