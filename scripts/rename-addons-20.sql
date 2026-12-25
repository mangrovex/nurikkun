-- Run offline on Odoo 20 before updating the module list.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL lock_timeout = '5s';
LOCK TABLE ir_module_module IN SHARE ROW EXCLUSIVE MODE;
DO $$
DECLARE
    src text;
    dst text;
BEGIN
    FOR src, dst IN VALUES
        ('payment_onvopaycard', 'payment_onvo_pay_card'),
        ('iap_alternative_provider', 'erabu_iap'),
        ('mw_gti_api', 'l10n_cr_gti_collection'),
        ('smartolt_connector', 'connector_smartolt'),
        ('trapemn_connector', 'connector_trapemn'),
        ('sale_subscription_isp', 'sale_subscription_isp_plan'),
        ('industry_fsm_equipment', 'project_isp_equipment'),
        ('sms_sngcr', 'sms_sngcr_gateway')
    LOOP
        IF NOT EXISTS (SELECT FROM ir_module_module WHERE name = src) THEN
            CONTINUE;
        END IF;
        IF EXISTS (SELECT FROM ir_module_module WHERE name = dst)
           OR EXISTS (SELECT FROM ir_model_data WHERE module = dst) THEN
            RAISE EXCEPTION 'Conflicting modules % and %. Restore the pre-refresh backup.', src, dst;
        END IF;
        UPDATE ir_module_module SET name = dst WHERE name = src;
        UPDATE ir_module_module_dependency SET name = dst WHERE name = src;
        UPDATE ir_module_module_exclusion SET name = dst WHERE name = src;
        UPDATE ir_model_data SET module = dst WHERE module = src;
        UPDATE ir_model_data SET name = 'module_' || dst
            WHERE module = 'base' AND model = 'ir.module.module' AND name = 'module_' || src;
        UPDATE ir_ui_view SET arch_fs = dst || substr(arch_fs, length(src) + 1)
            WHERE starts_with(arch_fs, src || '/');
        UPDATE ir_ui_view SET key = dst || substr(key, length(src) + 1)
            WHERE starts_with(key, src || '.');
        UPDATE ir_ui_menu SET web_icon = dst || substr(web_icon, length(src) + 1)
            WHERE starts_with(web_icon, src || ',');
        UPDATE ir_attachment SET url = '/' || dst || substr(url, length(src) + 2)
            WHERE starts_with(url, '/' || src || '/');
        UPDATE ir_module_module SET icon = '/' || dst || substr(icon, length(src) + 2)
            WHERE starts_with(icon, '/' || src || '/');
        UPDATE ir_config_parameter SET key = dst || substr(key, length(src) + 1)
            WHERE starts_with(key, src || '.');
    END LOOP;
END $$;
COMMIT;
