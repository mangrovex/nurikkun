# Estructura de la fuente de verdad

```
docs/                              (opcional: negocio y arquitectura)
├── producto/
│   ├── actores/            ACT-001-cliente.md
│   ├── casos-uso/          CU-001-registrar-embarque.md
│   ├── recorridos/         REC-001-alta-cliente.md
│   ├── reglas/             REG-001-plazo-devolucion.md
│   ├── requisitos/         REQ-001-factura-electronica.md
│   └── comportamientos/    COMP-001-….md   (solo en repositorios que ya los tenían; en nuevos, los COMP viven como escenarios de OpenSpec)
├── arquitectura/           (arc42, un archivo por sección o subsección)
│   ├── 01-introduccion-objetivos.md
│   ├── 02-restricciones.md
│   ├── 03-contexto-alcance.md
│   ├── 04-estrategia-solucion.md
│   ├── 05-bloques/         BLQ-001-modulo-<nombre>.md
│   ├── 06-ejecucion.md
│   ├── 07-despliegue.md
│   ├── 08-conceptos-transversales.md
│   ├── 10-calidad.md
│   ├── 11-riesgos-deuda.md
│   └── 12-glosario.md
└── adr/                    ADR-001-<decision>.md

openspec/
├── project.md              (convenciones del proyecto, si existe)
├── specs/                  verdad vigente del comportamiento
│   └── <capacidad>/spec.md
└── changes/                cambios en curso (temporales; reemplazan a docs/entregas)
    ├── <id-del-cambio>/
    │   ├── proposal.md
    │   ├── design.md
    │   ├── tasks.md
    │   └── specs/<capacidad>/spec.md
    └── archive/            cambios ya archivados
```

## Prefijos de ID

| Prefijo | Tipo | Dónde vive |
|---|---|---|
| ACT | Actor | docs/producto/actores |
| CU | Caso de uso | docs/producto/casos-uso |
| REC | Recorrido | docs/producto/recorridos |
| REG | Regla de negocio | docs/producto/reglas |
| REQ | Requisito | docs/producto/requisitos |
| COMP | Comportamiento (WHEN/THEN) | escenario de OpenSpec: `#### Scenario: COMP-### …` |
| BLQ | Bloque de construcción (arc42 §5) | docs/arquitectura/05-bloques |
| ADR | Registro de decisión de arquitectura | docs/adr |

Un ID nunca se reutiliza, ni siquiera después de retirar la definición.

## Estados (definiciones en docs/)

- `borrador`: propuesta; no se implementa sin confirmación humana.
- `activa`: vigente; es la verdad.
- `retirada`: ya no aplica; se conserva con `reemplazada_por:` si corresponde.

En OpenSpec, el equivalente es: lo que está en `openspec/specs/` es vigente; lo que está en `openspec/changes/` es propuesta; lo retirado se expresa con `## REMOVED Requirements` en un cambio.

Git guarda el historial: no hace falta copiar versiones anteriores dentro del archivo.

## Frontmatter común (definiciones en docs/)

```yaml
---
id: REG-001
tipo: regla
estado: activa          # borrador | activa | retirada
titulo: Plazo de devolución
responsable: producto   # quién decide sobre esta definición
enlaces: [CU-003, COMP-001, COMP-002]
reemplazada_por:        # solo si estado = retirada
pregunta:               # duda abierta, si la hay
---
```
