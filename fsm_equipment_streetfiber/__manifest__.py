
{
    "name": "FSM Equipment Streetfiber",
    "version": "17.0.1.0.0",
    "summary": "Add the notion of client equipment for Field Service",
    "category": "Services/Field Service",
    "author": "Manexware S.A.",
    "website": "https://www.manexware.com",
    "license": "LGPL-3",
    "depends": ["industry_fsm", "account", "contacts", "incrementing_sequence_mixin", "smart_olt_connector"],
    "data": [
        "security/ir.model.access.csv",
        "views/equipment_views.xml",
        "views/res_partner_views.xml",
        "views/project_task_views.xml"
    ],
    "assets": {},
    "installable": True,
    "auto_install": False,
}
