---
name: odoo-module-naming
description: Name, review, or rename Odoo addons according to Manexware's module naming policy. Use when proposing a new addon technical name, checking naming compliance, reviewing manifest identity metadata, or assessing an addon rename.
---

# Odoo Module Naming

Apply Manexware's naming policy to Odoo addons without changing historical technical names by default.

## Required reference

Before proposing, creating, approving, or renaming an addon, read [references/MW-DEV-001-nomenclatura-modulos-odoo.md](references/MW-DEV-001-nomenclatura-modulos-odoo.md) completely. Treat it as the authoritative policy; do not rely on a summary when making a naming decision.

## Workflow

1. Determine whether the addon is reusable, client-specific, a localization, an external integration, or an extension.
2. Search the repository and relevant Odoo, Enterprise, OCA, third-party, and planned dependencies for equivalent functionality and technical-name collisions. State which sources were actually checked; do not claim unavailable sources were verified.
3. Select the most specific established functional domain and describe one concrete responsibility in English `snake_case`.
4. Validate the proposed name and directory name against every mandatory rule and the policy checklist.
5. When creating an addon, verify that `__manifest__.py` explicitly declares applicable `author`, `maintainer`, `website`, and `license` metadata while preserving third-party authorship.
6. Report the recommended technical name, rationale, checks performed, unresolved collision risks, and any exception requiring approval.

## Compatibility boundary

Do not rename an existing or historical addon merely because its name does not follow the current policy. A rename requires explicit authorization and an inventory of dependencies, XML IDs, code references, database metadata, installed environments, backups, migration steps, and non-production tests before implementation.

