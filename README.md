# Nurikkun · Odoo 20 para ISP en Costa Rica

[Nurikkun](https://mangrovex.github.io/nurikkun) reúne módulos propios y de terceros para proveedores de servicios de internet en Costa Rica. La rama `20.0` incluye integraciones de red, gestión de suscripciones y equipos, mensajería y cobros.

## Catálogo de módulos

<!-- catalog:start -->

**22 módulos instalables** · 20 compatibles con Community · 2 requieren Enterprise.

### [Módulos propios](addons/) (10)

| Módulo | Nombre en Odoo | Edición mínima |
| --- | --- | --- |
| [`connector_smartolt`](addons/connector_smartolt/) | SmartOLT · Gestión de redes ópticas | Community |
| [`connector_trapemn`](addons/connector_trapemn/) | Trapemn · Gestión de clientes | Community |
| [`erabu_iap`](addons/erabu_iap/) | IAP Alternative Provider | Community |
| [`l10n_cr_gti_collection`](addons/l10n_cr_gti_collection/) | Costa Rica · Cobros GTI | Community |
| [`payment_onvo_pay_api`](addons/payment_onvo_pay_api/) | ONVO · Cliente API y Checkout | Community |
| [`payment_onvo_pay_card`](addons/payment_onvo_pay_card/) | ONVO PAY - Tarjetas (Costa Rica) | Community |
| [`payment_onvo_pay_sinpe`](addons/payment_onvo_pay_sinpe/) | ONVO · SINPE Móvil en Checkout | Community |
| [`project_isp_equipment`](addons/project_isp_equipment/) | Instalaciones · Equipos de internet | Enterprise |
| [`sale_subscription_isp_plan`](addons/sale_subscription_isp_plan/) | Suscripciones · Planes de internet | Enterprise |
| [`sms_sngcr_gateway`](addons/sms_sngcr_gateway/) | Costa Rica · SMS con SNGCR | Community |

### [Localización de Costa Rica](third_party/l10n_cr/) (8)

| Módulo | Nombre en Odoo | Edición mínima |
| --- | --- | --- |
| [`cabys`](third_party/l10n_cr/cabys/) | Catálogo de bienes y servicios para uso tributario y Cuentas Nacionales | Community |
| [`cr_electronic_invoice`](third_party/l10n_cr/cr_electronic_invoice/) | Facturación electrónica Costa Rica | Community |
| [`cr_electronic_invoice_install`](third_party/l10n_cr/cr_electronic_invoice_install/) | Instalador de FE CR | Community |
| [`cr_electronic_invoice_pos`](third_party/l10n_cr/cr_electronic_invoice_pos/) | Facturación electrónica Costa Rica POS | Community |
| [`cr_import_vendor_bills`](third_party/l10n_cr/cr_import_vendor_bills/) | Importador de Facturas de Proveedores | Community |
| [`l10n_cr_country_codes`](third_party/l10n_cr/l10n_cr_country_codes/) | Códigos País para Facturación electrónica Costa Rica | Community |
| [`l10n_cr_hacienda_info_query`](third_party/l10n_cr/l10n_cr_hacienda_info_query/) | Consultar Información de Clientes en Hacienda Costa Rica | Community |
| [`res_currency_cr_adapter`](third_party/l10n_cr/res_currency_cr_adapter/) | Costa Rica Currency Adapter | Community |

### [Odoo Community Association (OCA)](third_party/oca/) (4)

| Módulo | Nombre en Odoo | Edición mínima |
| --- | --- | --- |
| [`account_financial_report`](third_party/oca/account_financial_report/) | Account Financial Reports | Community |
| [`date_range`](third_party/oca/date_range/) | Date Range | Community |
| [`report_xlsx`](third_party/oca/report_xlsx/) | Base report xlsx | Community |
| [`report_xlsx_helper`](third_party/oca/report_xlsx_helper/) | Report xlsx helpers | Community |

<!-- catalog:end -->

Consulta el [detalle de funciones, versiones y licencias](addons/README.md) y la [guía de ONVO](docs/onvo.md) para elegir qué instalar.

## Instalación nueva

1. Prepara Odoo 20 Community y PostgreSQL. Para instalar el catálogo completo, añade también las fuentes de Enterprise 20. Define `ODOO_ROOT` como la ruta del repositorio Community y activa su entorno virtual.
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

El [lanzador de pruebas](scripts/test-odoo20.sh) instala y actualiza el conjunto completo en Enterprise o los módulos compatibles con Community. Comprueba el estado, la versión y la ruta de cada módulo tras ambas fases. Usa bases desechables distintas con prefijo `scratch_nuri` y un filestore aislado. Define `ODOO_ROOT`, `ODOO_CONF` y, para Enterprise, `ODOO_ENTERPRISE`. Las pruebas web requieren Chrome y `websocket-client`.

```bash
TEST_DB=scratch_nuri_ee bash scripts/test-odoo20.sh
ODOO_EDITION=community TEST_DB=scratch_nuri_ce bash scripts/test-odoo20.sh
```

### Pruebas en GitHub Actions

El [flujo de Odoo 20](.github/workflows/odoo20-tests.yml) ejecuta Community en los PR contra `20.0`, en cada push a esa rama y desde [Run workflow](https://github.com/mangrovex/nurikkun/actions/workflows/odoo20-tests.yml). Enterprise se ejecuta una vez habilitado, solo con un push a `20.0` o una ejecución manual sobre esa rama. Los PR no reciben acceso al código privado.

Cada edición usa un runner independiente con PostgreSQL 16, Python 3.12 y Chrome. El flujo obtiene las fuentes de la rama `20.0` de Odoo, regenera las dependencias en el runner y ejecuta el mismo lanzador que las pruebas locales. Instala en una base vacía, actualiza en esa misma base y exige que se ejecuten pruebas en ambas fases. Comprueba la edición, el estado, la versión y la ruta de cada módulo. El resumen muestra los resultados de ambas fases. No se publican bases de datos ni archivos de Enterprise.

La selección de módulos sigue el catálogo del sitio. Community excluye los que requieren Enterprise directa o indirectamente. Al incorporar una nueva dependencia externa de Enterprise, actualiza `ENTERPRISE_DEPS` en [generate.py](sites/nurikkun-cr/generate.py).

#### Activar Enterprise

1. En **Settings → Environments**, crea el entorno `odoo-enterprise`. En **Deployment branches and tags**, selecciona **Selected branches and tags** y permite únicamente la rama `20.0`.
2. Añade al entorno el secreto `ODOO_ENTERPRISE_TOKEN` con una credencial autorizada para leer el contenido de `odoo/enterprise`. Usa acceso de solo lectura limitado a ese repositorio. Mantén la credencial fuera del código y de los secretos generales del repositorio.
3. En **Settings → Secrets and variables → Actions → Variables**, crea la variable de repositorio `ODOO_ENTERPRISE_ENABLED` con el valor `true`. El flujo consulta esta variable antes de acceder al entorno.
4. Ejecuta **Run workflow** sobre `20.0` y revisa los dos resultados. Mientras la variable esté desactivada, Enterprise figurará como omitido. Si la activas y la credencial falta o caducó, fallará la descarga privada.

## Actualización de las dependencias

El [flujo de GitHub Actions](.github/workflows/nurikkun-readmes.yml) genera las dependencias junto con los README al integrar cambios en `20.0`. Actualiza `external_dependencies.python` en los manifiestos de los módulos instalables. Usa nombres de distribuciones de Python y especificadores PEP 508 sin URL. Los ejecutables de `bin` se instalan por separado.

- `requirements.txt` reúne las dependencias de `addons`.
- `third_party/requirements.txt` reúne las de OCA e incluye `third_party/l10n_cr/requirements.txt`, generado para la instalación independiente de Costa Rica.

Los archivos se regeneran completos. Mantén los límites de versión adicionales en `BOUNDS` de [generate_requirements.py](sites/nurikkun-cr/generate_requirements.py). Se aplican junto con las restricciones del manifiesto mientras algún módulo requiera el paquete. El flujo valida la sintaxis y muestra las diferencias en los PR. No instala los paquetes declarados por los módulos.

Para reproducir la generación en un entorno virtual de desarrollo, instala `python3 -m pip install packaging==25.0` y ejecuta `python3 sites/nurikkun-cr/generate_requirements.py`. Añade `--check` para detectar diferencias sin escribir.

## Actualización de los README

El [flujo de los README](.github/workflows/nurikkun-readmes.yml) valida los catálogos en los PR. Al integrar cambios en los manifiestos, los generadores, los textos o los README en `20.0`, GitHub Actions guarda los cambios de los cuatro catálogos en un único commit si hay diferencias. También puedes ejecutar el flujo manualmente sobre `20.0`.

Desde la raíz, ejecuta `python3 sites/nurikkun-cr/generate_readmes.py` para regenerarlos o añade `--check` para comprobarlos sin escribir. Mantén el texto manual fuera de los marcadores del catálogo. El README principal y el de `addons` incluyen todos los grupos. Los de [Costa Rica](third_party/l10n_cr/README.md) y [OCA](third_party/oca/README.md) incluyen solo sus módulos y generan la lista para los comandos de cada guía. Los cuatro archivos comparten con el sitio las reglas de selección y edición mínima. El detalle de funciones usa la introducción en español de `editorial.json` cuando existe y, en su defecto, el resumen o nombre del manifiesto.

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
