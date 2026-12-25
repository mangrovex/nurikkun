# Nurikkun · Odoo 20 para ISP en Costa Rica

[Nurikkun](https://mangrovex.github.io/nurikkun) reúne diez módulos mantenidos por mangrovex para proveedores de servicios de internet en Costa Rica. La rama `20.0` incluye integraciones de red, gestión de suscripciones y equipos, mensajería y cobros.

| Área | Módulos | Edición mínima |
| --- | --- | --- |
| Red y clientes | `connector_smartolt`, `connector_trapemn` | Community |
| SMS | `erabu_iap`, `sms_sngcr_gateway` | Community |
| Cobros GTI | `l10n_cr_gti_collection` | Community |
| Pagos ONVO | `payment_onvo_pay_api`, `payment_onvo_pay_card`, `payment_onvo_pay_sinpe` | Community |
| Planes e instalaciones | `sale_subscription_isp_plan`, `project_isp_equipment` | Enterprise |

El conjunto completo incluye también ocho módulos de [localización de Costa Rica](third_party/l10n_cr/README.md) y cuatro de [informes de OCA](third_party/oca/README.md).

Consulta el [catálogo de módulos](addons/README.md) y la [guía de ONVO](docs/onvo.md) para elegir qué instalar.

## Instalación nueva

1. Prepara Odoo 20 Community y PostgreSQL. Para instalar los 22 módulos, añade también las fuentes de Enterprise 20. Define `ODOO_ROOT` como la ruta del repositorio Community y activa su entorno virtual.
2. Desde la raíz de Nurikkun, instala las dependencias de Odoo y del proyecto en el mismo entorno.

   ```bash
   python -m pip install -r "$ODOO_ROOT/requirements.txt" -r requirements.txt
   python -m pip install -r third_party/requirements.txt
   ```

   Instala las dependencias de terceros en el segundo paso porque CABYS requiere una versión de `openpyxl` posterior a la fijada por Odoo.
3. Añade a `addons_path` las rutas absolutas de `addons`, `third_party/l10n_cr` y `third_party/oca` del proyecto. Conserva las rutas de Odoo y coloca Enterprise antes de Community cuando corresponda.
4. Reinicia Odoo, actualiza la lista de aplicaciones e instala los módulos elegidos. Para tarjetas instala `payment_onvo_pay_card`. Para incluir SINPE Móvil instala `payment_onvo_pay_sinpe`, que incorpora las dependencias de ONVO.

## Actualización de una base existente

Antes de desplegar, respalda la base, el filestore y el código anterior. Ensaya la [migración a Odoo 20](docs/migracion-20.md) y el [renombrado de módulos](docs/renombrado.md) en una copia. Comprueba si hay módulos históricos instalados y migra sus datos antes de retirar el código. Esto incluye los nombres anteriores `payment_onvopaycard` e `iap_alternative_provider`.

Con FE-CR instalado, GTI exige facturas publicadas con `state_tributacion = aceptado` para el cobro. Si GTI no encuentra el campo `state_tributacion`, la consulta de deuda queda bloqueada por defecto. Revisa el criterio de aceptación fiscal con la compañía antes de habilitar una alternativa.

## Pruebas

El [lanzador de pruebas](scripts/test-odoo20.sh) instala y actualiza los 22 módulos en Enterprise o los 20 compatibles con Community. Comprueba el estado, la versión y la ruta de cada módulo tras ambas fases. Usa bases desechables distintas con prefijo `scratch_nuri` y un filestore aislado. Define `ODOO_ROOT`, `ODOO_CONF` y, para Enterprise, `ODOO_ENTERPRISE`. Las pruebas web requieren Chrome y `websocket-client`.

```bash
TEST_DB=scratch_nuri_ee bash scripts/test-odoo20.sh
ODOO_EDITION=community TEST_DB=scratch_nuri_ce bash scripts/test-odoo20.sh
```

## Publicación del sitio

El [flujo de GitHub Pages](.github/workflows/nurikkun-pages.yml) genera el catálogo en cada PR y publica en [mangrovex.github.io/nurikkun](https://mangrovex.github.io/nurikkun/) al integrar en `20.0` cambios en el sitio, el flujo o los archivos `__manifest__.py` de `addons`, `third_party/l10n_cr` y `third_party/oca`. Solo se publica el contenido de `sites/nurikkun-cr/dist`.

Para actualizar la vista previa local, ejecuta `python3 sites/nurikkun-cr/generate.py` y abre `sites/nurikkun-cr/dist/index.html`. GitHub vuelve a generar ese archivo antes de publicar. Edita [la plantilla](sites/nurikkun-cr/index.template.html) para modificar la página. El generador usa la biblioteca estándar de Python y lee los manifiestos sin ejecutar su código.

- Cada módulo instalable debe tener un nombre técnico único y versión `20.0.*`. La carpeta determina el grupo. Los módulos con `installable=False` se excluyen.
- Las fichas nuevas toman el nombre, el resumen y la categoría del manifiesto. Puedes añadir textos en español, iconos, créditos y nombres históricos en [editorial.json](sites/nurikkun-cr/editorial.json). El orden de sus entradas fija el orden de las fichas destacadas. Las demás se ordenan alfabéticamente por nombre técnico.
- La edición mínima se calcula a partir de las dependencias directas e indirectas. Si incorporas una dependencia externa exclusiva de Enterprise, añádela a `ENTERPRISE_DEPS` en [generate.py](sites/nurikkun-cr/generate.py).

Para repetir un despliegue, abre [Publicar Nurikkun en GitHub Pages](https://github.com/mangrovex/nurikkun/actions/workflows/nurikkun-pages.yml), selecciona **Run workflow** y elige `20.0`. La fuente de Pages debe permanecer en **GitHub Actions**. Mantén los archivos WOFF2 de Mangrovex Typeface y su licencia en `dist/fonts/`.

## Licencias y créditos

El repositorio conserva la [licencia AGPL-3](LICENSE). Consulta la licencia de cada módulo en su `__manifest__.py`. El proyecto incluye módulos LGPL-3 y AGPL-3, así como el fork de tarjetas ONVO de FacturaOdooCR.com bajo OPL-1. El módulo `erabu_iap` deriva del trabajo de Akretion y OCA.

El proyecto original se basó en OdooCR, con aportes de Fabián Artavia, Rolando Quirós, José Artavia y Cristopher Morales.
