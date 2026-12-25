# Plantillas

Las definiciones de `docs/` llevan el frontmatter común descrito en `estructura.md`. Los archivos de OpenSpec no llevan frontmatter.

## Actor (ACT)
```markdown
---
id: ACT-001
tipo: actor
estado: activa
titulo: Cliente
enlaces: [CU-001]
---
Quién es, qué necesita, qué permisos tiene en el sistema (grupo de Odoo si aplica).
```

## Caso de uso (CU)
```markdown
---
id: CU-001
tipo: caso-uso
estado: activa
titulo: Registrar embarque
enlaces: [ACT-001, REG-004, COMP-010]
---
**Actor:** ACT-001
**Objetivo:** …
**Flujo principal:** 1. … 2. …
**Alternativas:** …
**Reglas que aplica:** REG-004
```

## Regla de negocio (REG)
```markdown
---
id: REG-001
tipo: regla
estado: activa
titulo: Plazo de devolución
responsable: producto
enlaces: [CU-003, COMP-001, COMP-002]
---
Una devolución solo se acepta dentro de 14 días desde la entrega.
**Por qué:** …
```

## Requisito (REQ)
```markdown
---
id: REQ-001
tipo: requisito
estado: activa
titulo: Factura electrónica SRI
enlaces: [CU-005, ADR-003]
---
Qué debe cumplir el sistema y cómo se mide.
```

## ADR
```markdown
---
id: ADR-001
tipo: adr
estado: activa
titulo: Usar cola de trabajos para sincronización con SAP
enlaces: [BLQ-002, REQ-004]
---
**Contexto:** …
**Decisión:** …
**Alternativas consideradas:** …
**Consecuencias:** …
```

## Cambio de OpenSpec

### proposal.md
```markdown
# Propuesta: <título>

## Por qué
Problema y valor.

## ¿Debe existir?
CU / REG / REQ que lo justifican: CU-003, REG-001.

## Qué cambia
- …

## Fuera de alcance
- …

## Riesgos y preguntas abiertas
- …

## Impacto
- Specs afectadas: <capacidad>
- Código: …
- Dependencias y licencias: …
```

### specs/<capacidad>/spec.md
```markdown
## ADDED Requirements

### Requirement: Rechazo de devoluciones fuera de plazo
El sistema MUST rechazar las devoluciones solicitadas fuera del plazo definido en REG-001.

#### Scenario: COMP-001 Devolución fuera de plazo
- **WHEN** el cliente solicita la devolución de una entrega realizada hace 15 días
- **THEN** el sistema la rechaza con el mensaje "Fuera de plazo"

#### Scenario: COMP-002 Devolución dentro de plazo
- **WHEN** el cliente solicita la devolución de una entrega realizada hace 10 días
- **THEN** el sistema crea la devolución en estado borrador
```

### design.md
```markdown
# Diseño técnico: <título>

## Contexto
## Objetivos / No objetivos
## Decisiones
### D1. …
*Alternativa descartada:* …
## Modelo de datos
## Seguridad
## Riesgos
| Riesgo | Mitigación |
## Preguntas abiertas
```

### tasks.md
```markdown
## 1. <bloque>
- [ ] 1.1 …
- [ ] 1.2 Pruebas de COMP-001 y COMP-002

## N. Cierre
- [ ] N.1 Revisión del cambio contra la spec
- [ ] N.2 Archivar el cambio en OpenSpec
```

### Prueba en Odoo que cita el comportamiento
```python
def test_devolucion_fuera_de_plazo(self):
    """COMP-001: Devolución fuera de plazo."""
    ...
```

## Cierre del cambio
```markdown
- Creados: …
- Modificados: …
- Retirados: …
- Pendiente de decisión humana: …
```
