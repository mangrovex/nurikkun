# Nurikkun · Odoo 20 para ISP en Costa Rica

Añade esta carpeta a `addons_path` junto con Community y Enterprise. El [sitio de Nurikkun](https://mangrovex.github.io/nurikkun) presenta los diez módulos para proveedores de servicios de internet (ISP) con localización de Costa Rica. Consulta la [migración de referencias](../docs/renombrado.md) antes de actualizar una instalación existente.

[Vista previa de los iconos y banners de los diez módulos](../docs/modulos.png)

| Módulo | Función |
| --- | --- |
| `project_isp_equipment` | Equipos, tareas de instalación y entregas de material |
| `sale_subscription_isp_plan` | Planes de internet, quintiles y estado del servicio |
| `connector_smartolt` | Perfiles, autorización y operación de ONU |
| `connector_trapemn` | Acceso a Trapemn por compañía |
| `sms_sngcr_gateway` | Envío por SNGCR desde la cuenta IAP de SMS |
| `l10n_cr_gti_collection` | Consultas, cobros y reversiones en colones |
| `erabu_iap` | Selección de proveedores alternativos IAP, de Akretion y OCA bajo AGPL-3 |
| `payment_onvo_pay_api` | Cliente de la API de ONVO y firmas de webhooks |
| `payment_onvo_pay_card` | Checkout de ONVO, de FacturaOdooCR.com bajo OPL-1 |
| `payment_onvo_pay_sinpe` | SINPE Móvil en colones para ONVO |

Para instalar los diez módulos juntos, usa Odoo 20 Enterprise. Los módulos `sale_subscription_isp_plan` y `project_isp_equipment` requieren Enterprise. Los otros ocho se pueden instalar por separado en Community. Al instalar `sms_sngcr_gateway`, Odoo instala también `erabu_iap`.

Consulta la [configuración de ONVO](../docs/onvo.md) y la [guía de migración y pruebas](../docs/migracion-20.md) antes de desplegar.
