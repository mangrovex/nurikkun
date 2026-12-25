# MW-DEV-001 — Política de nomenclatura de módulos Odoo

**Empresa:** Manexware  
**Versión:** 1.0  
**Estado:** Propuesta para aprobación  
**Fecha:** 25 de noviembre de 2026

## 1. Objetivo

Estandarizar los nombres técnicos de los módulos Odoo desarrollados por Manexware, facilitando su ordenamiento alfabético por dominio funcional, identificación, reutilización y mantenimiento en los repositorios Git.

## 2. Alcance

Aplica a todos los módulos nuevos, incluidos desarrollos reutilizables, personalizaciones de clientes, localizaciones, integraciones y extensiones de módulos existentes.

## 3. Regla general

```text
<dominio>_<funcionalidad>[_<especializacion>]
```

El dominio funcional debe aparecer primero. La funcionalidad debe describir el propósito específico del módulo. La especialización se añade únicamente cuando corresponde.

Queda prohibido utilizar prefijos corporativos como `manex_`, `manexware_` o `mw_` en módulos nuevos. La autoría se identifica en el manifest, no en el nombre técnico.

## 4. Dominios funcionales

| Dominio | Área |
|---|---|
| `account_` | Contabilidad y facturación |
| `account_asset_` | Activos fijos |
| `base_` | Funcionalidades transversales |
| `connector_` | Conectores externos generales |
| `crm_` | CRM |
| `delivery_` | Transporte y entregas |
| `helpdesk_` | Soporte |
| `hr_` | Recursos humanos |
| `hr_attendance_` | Asistencias |
| `hr_holidays_` | Vacaciones y permisos |
| `hr_payroll_` | Nómina |
| `knowledge_` | Gestión del conocimiento |
| `l10n_` | Localizaciones |
| `mail_` | Mensajería |
| `mrp_` | Manufactura |
| `payment_` | Proveedores de pago |
| `pos_` | Punto de venta |
| `product_` | Productos |
| `project_` | Proyectos |
| `purchase_` | Compras |
| `sale_` | Ventas |
| `stock_` | Inventario |
| `web_` | Framework e interfaz web |
| `website_` | Sitio web |

El catálogo podrá ampliarse siguiendo los nombres técnicos de las aplicaciones de Odoo.

## 5. Convenciones por tipo de desarrollo

| Tipo | Formato | Ejemplos |
|---|---|---|
| Reutilizable | `dominio_funcionalidad` | `sale_discount_approval`, `stock_warehouse_restriction` |
| Exclusivo de cliente | `dominio_funcionalidad_cliente` | `stock_dispatch_farletza`, `account_invoice_format_exatech` |
| Localización | `l10n_pais_funcionalidad` | `l10n_ec_ats_extended`, `l10n_cr_edi_exemption` |
| Integración externa | `dominio_proveedor[_funcionalidad]` | `payment_placetopay`, `connector_setplex` |
| Extensión | `modulo_original_funcionalidad` | `payment_placetopay_recurring` |

- El identificador del cliente siempre se coloca al final y solo si el desarrollo es exclusivo.
- En localizaciones se utiliza el código de país ISO 3166-1 alfa-2 en minúsculas.
- Las integraciones se agrupan bajo el dominio correspondiente; `connector_` se reserva para conectores generales.
- Las extensiones deben conservar el nombre del módulo base cuando resulte apropiado para agruparlas.
- Todos los ejemplos son ilustrativos y requieren verificar disponibilidad del nombre antes de utilizarlos.

## 6. Reglas obligatorias

1. Utilizar inglés, minúsculas y `snake_case`, con caracteres ASCII.
2. Comenzar por el dominio funcional correspondiente.
3. Describir una responsabilidad funcional concreta.
4. No utilizar prefijos corporativos, nombres de desarrolladores ni versiones de Odoo.
5. Evitar términos ambiguos como `custom`, `extra`, `fix`, `new` o `general` cuando no describan la funcionalidad.
6. Verificar que el nombre no colisione con módulos de Odoo Community, Enterprise, OCA o terceros presentes o previstos en el entorno.
7. Revisar si ya existe una implementación equivalente antes de crear un módulo.
8. Mantener el nombre técnico estable entre versiones de Odoo.
9. Utilizar el nombre técnico como nombre de la carpeta del módulo.
10. Identificar correctamente autoría, mantenimiento y licencia en `__manifest__.py`.

## 7. Ejemplos de ordenamiento

```text
account_invoice_validation/
account_payment_approval/
hr_payroll_settlement_bankers/
payment_placetopay/
payment_placetopay_recurring/
pos_auto_lot_selection/
purchase_order_approval/
sale_discount_approval/
stock_dispatch_farletza/
stock_warehouse_restriction/
```

## 8. Metadatos del manifest

Para desarrollos propios, identificar a Manexware mediante los campos correspondientes, sin eliminar la autoría original de componentes de terceros.

```python
{
    "name": "Sales Discount Approval",
    "summary": "Approval workflow for sales discounts",
    "version": "19.0.1.0.0",
    "author": "Manexware",
    "maintainer": "Manexware",
    "website": "https://www.manexware.com",
    "depends": ["sale_management"],
    "installable": True,
    "application": False,
}
```

La licencia deberá declararse explícitamente según los derechos y condiciones de distribución aplicables. La versión del ejemplo corresponde a Odoo 19 y no forma parte del nombre técnico.

## 9. Control de cumplimiento

El desarrollador deberá verificar el estándar antes de crear el módulo. El responsable de revisión técnica deberá comprobarlo antes de aprobar el pull request.

- [ ] Dominio funcional correcto al inicio.
- [ ] Nombre en inglés y `snake_case`.
- [ ] Funcionalidad específica y alcance definido.
- [ ] Sin prefijos corporativos ni versiones.
- [ ] Sin colisiones ni duplicación de funcionalidades.
- [ ] Identificador del cliente al final, únicamente cuando corresponda.
- [ ] Manifest con autoría, mantenimiento y licencia correctos.

Se recomienda incorporar esta política en Odoo Knowledge y en el `CONTRIBUTING.md` de los repositorios, además de automatizar las validaciones de nomenclatura mediante CI. La validación automática deberá distinguir módulos nuevos de módulos históricos y no sustituye la revisión funcional.

## 10. Módulos existentes

No se realizará un renombramiento masivo de módulos existentes. Los nombres históricos podrán mantenerse para preservar la compatibilidad.

Todo renombramiento deberá contar con una justificación técnica, revisión de dependencias, XML IDs, referencias de código y metadatos de instalación, respaldo, procedimiento de migración y pruebas en un ambiente no productivo antes de su despliegue.

## 11. Vigencia y excepciones

La política será obligatoria para desarrollos nuevos a partir de su aprobación por la dirección técnica. Cualquier excepción deberá justificarse y aprobarse antes de incorporar el módulo al repositorio.

**Principio rector:** primero el dominio funcional, después la funcionalidad y finalmente la especialización. Nunca la empresa desarrolladora.
