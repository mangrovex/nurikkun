# Nurikkun · Odoo 20 para ISP en Costa Rica

Consulta la [instalación del proyecto](../README.md#instalación-nueva) para configurar las tres rutas de módulos y la [migración de referencias](../docs/renombrado.md) antes de actualizar una instalación existente.

[Sitio de Nurikkun](https://mangrovex.github.io/nurikkun/) · [Iconos y banners de los módulos propios](../docs/modulos.png)

## Catálogo de módulos

<!-- catalog:start -->

**22 módulos instalables** · 20 compatibles con Community · 2 requieren Enterprise.

### [Módulos propios](./) (10)

| Módulo | Función | Versión | Licencia | Edición mínima |
| --- | --- | --- | --- | --- |
| [`connector_smartolt`](./connector_smartolt/) | Consulta perfiles de velocidad y gestiona terminales de fibra óptica (ONU). | 20.0.1.1.0 | LGPL-3 | Community |
| [`connector_trapemn`](./connector_trapemn/) | Conecta Odoo con Trapemn para dar de alta clientes y gestionar sus dispositivos. | 20.0.1.1.0 | LGPL-3 | Community |
| [`erabu_iap`](./erabu_iap/) | Elige el proveedor de la cuenta que Odoo utiliza para enviar mensajes. | 20.0.1.0.0 | AGPL-3 | Community |
| [`l10n_cr_gti_collection`](./l10n_cr_gti_collection/) | Consulta facturas pendientes en colones y registra cobros y reversiones desde GTI. | 20.0.1.1.0 | LGPL-3 | Community |
| [`payment_onvo_pay_api`](./payment_onvo_pay_api/) | Conecta Odoo con la API de ONVO y verifica la firma de las notificaciones de pago. | 20.0.1.2.0 | LGPL-3 | Community |
| [`payment_onvo_pay_card`](./payment_onvo_pay_card/) | Cobra facturas en colones o dólares desde la página de pago de ONVO. | 20.0.2.2.0 | OPL-1 | Community |
| [`payment_onvo_pay_sinpe`](./payment_onvo_pay_sinpe/) | Ofrece SINPE Móvil para pagar facturas en colones a través de ONVO. | 20.0.1.2.0 | LGPL-3 | Community |
| [`project_isp_equipment`](./project_isp_equipment/) | Vincula los equipos del cliente con su suscripción, las tareas de instalación y las entregas. | 20.0.1.1.0 | LGPL-3 | Enterprise |
| [`sale_subscription_isp_plan`](./sale_subscription_isp_plan/) | Calcula el precio de cada plan según la modalidad, el quintil y los servicios contratados. | 20.0.1.1.0 | AGPL-3 | Enterprise |
| [`sms_sngcr_gateway`](./sms_sngcr_gateway/) | Envía mensajes de texto desde Odoo a través de una cuenta de SNGCR. | 20.0.1.2.0 | AGPL-3 | Community |

### [Localización de Costa Rica](../third_party/l10n_cr/) (8)

| Módulo | Función | Versión | Licencia | Edición mínima |
| --- | --- | --- | --- | --- |
| [`cabys`](../third_party/l10n_cr/cabys/) | Asigna a los productos y servicios los códigos tributarios que se usan en las facturas. | 20.0.1.0.0 | OPL-1 | Community |
| [`cr_electronic_invoice`](../third_party/l10n_cr/cr_electronic_invoice/) | Genera comprobantes electrónicos y consulta su estado ante Hacienda. | 20.0.1.0.0 | AGPL-3 | Community |
| [`cr_electronic_invoice_install`](../third_party/l10n_cr/cr_electronic_invoice_install/) | Instala en conjunto los componentes de facturación electrónica de Costa Rica. | 20.0.1.0.0 | AGPL-3 | Community |
| [`cr_electronic_invoice_pos`](../third_party/l10n_cr/cr_electronic_invoice_pos/) | Emite tiquetes y facturas electrónicas desde el punto de venta de Odoo. | 20.0.1.0.0 | AGPL-3 | Community |
| [`cr_import_vendor_bills`](../third_party/l10n_cr/cr_import_vendor_bills/) | Crea borradores a partir de comprobantes XML recibidos por correo. | 20.0.1.0.1 | AGPL-3 | Community |
| [`l10n_cr_country_codes`](../third_party/l10n_cr/l10n_cr_country_codes/) | Organiza las direcciones por provincia, cantón, distrito y barrio. | 20.0.1.0.0 | AGPL-3 | Community |
| [`l10n_cr_hacienda_info_query`](../third_party/l10n_cr/l10n_cr_hacienda_info_query/) | Consulta los datos fiscales de un cliente o proveedor mediante su identificación. | 20.0.1.0.0 | AGPL-3 | Community |
| [`res_currency_cr_adapter`](../third_party/l10n_cr/res_currency_cr_adapter/) | Consulta los tipos de cambio de compra y venta del BCCR o de Hacienda. | 20.0.1.0.1 | AGPL-3 | Community |

### [Odoo Community Association (OCA)](../third_party/oca/) (4)

| Módulo | Función | Versión | Licencia | Edición mínima |
| --- | --- | --- | --- | --- |
| [`account_financial_report`](../third_party/oca/account_financial_report/) | Consulta el libro mayor, los diarios, el balance de comprobación y las partidas abiertas. | 20.0.1.0.0 | AGPL-3 | Community |
| [`date_range`](../third_party/oca/date_range/) | Define periodos reutilizables para filtrar registros e informes. | 20.0.1.0.1 | LGPL-3 | Community |
| [`report_xlsx`](../third_party/oca/report_xlsx/) | Genera archivos XLSX desde las acciones de informe de Odoo. | 20.0.1.0.1 | AGPL-3 | Community |
| [`report_xlsx_helper`](../third_party/oca/report_xlsx_helper/) | Reutiliza formatos, fórmulas y diseños de hojas de cálculo en informes personalizados. | 20.0.1.0.0 | AGPL-3 | Community |

<!-- catalog:end -->

## Instalación y procedencia

Para instalar el conjunto completo, usa Odoo 20 Enterprise. Al instalar `sms_sngcr_gateway`, Odoo instala también `erabu_iap`, derivado del trabajo de Akretion y OCA. El módulo `payment_onvo_pay_card` es un fork de FacturaOdooCR.com.

Consulta la [configuración de ONVO](../docs/onvo.md) y la [guía de migración y pruebas](../docs/migracion-20.md) antes de desplegar.
