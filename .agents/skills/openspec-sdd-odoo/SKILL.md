---
name: openspec-sdd-odoo
description: "Usar siempre que Manuel pida crear, modificar, especificar o planificar un módulo o cambio de software (Odoo u otro), o crear o actualizar reglas, casos de uso, specs o ADR: llevarlo por OpenSpec con fuente de verdad trazable antes de escribir código."
---

# SDD con OpenSpec y fuente de verdad

Manuel y su equipo desarrollan con Spec-Driven Development usando OpenSpec. Ningún módulo o cambio con impacto funcional se programa sin un cambio de OpenSpec que lo respalde, y la verdad vive en definiciones pequeñas, vigentes y trazables, no en planes que envejecen. La IA acelera la producción de código, pero no elimina la dificultad: la desplaza hacia decidir y validar. Esta skill protege esas dos cosas.

Flujo: Idea → Análisis → Propuesta → Especificación → Diseño → Tareas → Código → Validación → Archivo.

No aplicar a cambios triviales sin impacto funcional (un texto, un typo, un ajuste de estilo): hacerlos directo y decirlo.

## Principios

1. **La definición manda.** La verdad vigente está en `openspec/specs/` (comportamiento) y, si el repositorio los tiene, en `docs/producto/`, `docs/arquitectura/` y `docs/adr/` (negocio y diseño). Los cambios en `openspec/changes/` son temporales. Si un cambio contradice una definición `activa` o una spec vigente, gana la definición: detente y repórtalo.
2. **El código no es el producto.** Antes de implementar, confirma que el cambio responde a un caso de uso o regla existente. Si no hay ninguno, pregunta si debe existir antes de construirlo.
3. **Decir "no sé" es parte del trabajo.** Si una regla es ambigua, falta o hay que adivinar, no la rellenes con suposiciones: créala como `borrador`, márcala con `pregunta:` y sigue solo con lo que está claro.
4. **Un humano valida y puede rechazar.** Las decisiones de negocio, los criterios de calidad y la aprobación final son de las personas. Tú propones, implementas y dejas evidencia para revisar.
5. **El plan es provisional.** Cuando lo que aprendes al implementar contradice el plan, actualiza primero la spec o la definición; nunca agregues comportamiento no especificado en silencio.
6. **Contexto mínimo.** Carga solo los archivos de los IDs y capacidades afectados y sus enlaces directos. No leas carpetas completas.

## Dónde vive cada cosa

| Capa | Ubicación | Contenido |
|---|---|---|
| Negocio (opcional) | `docs/producto/` | Actores (ACT), casos de uso (CU), recorridos (REC), reglas (REG), requisitos (REQ) |
| Arquitectura (opcional) | `docs/arquitectura/`, `docs/adr/` | arc42, bloques (BLQ), decisiones (ADR) |
| Comportamiento vigente | `openspec/specs/<capacidad>/spec.md` | Requisitos y escenarios; cada escenario es un comportamiento (COMP) |
| Cambio en curso | `openspec/changes/<id-del-cambio>/` | proposal, design, tasks y deltas de specs |

Detalle de carpetas, prefijos de ID y estados en `references/estructura.md`; plantillas en `references/plantillas.md`.

## Flujo

### 1. Antes de escribir nada
- Si existe `openspec/`, lee las specs de las capacidades afectadas y revisa `openspec/changes/` por cambios en curso. Si existe `AGENTS.md` u `openspec/project.md`, sigue sus convenciones.
- Si no existe, indica que se inicializa con `openspec init` (o crea la estructura a mano si no hay CLI).
- Identifica los IDs afectados (`CU-004`, `REG-012`, `COMP-031`…). Si el pedido no menciona ninguno, búscalos por tema con `grep` en `docs/` y `openspec/specs/`. Lee solo esos archivos y sus enlaces; revisa los ADR enlazados a los bloques que vas a tocar.
- Ignora definiciones `retirada`. Si una `borrador` es necesaria, pregunta antes de implementarla.
- Si algo es ambiguo o contradictorio, dilo ahora, no al final. Haz como máximo una o dos preguntas, solo si cambian el alcance; lo demás, asúmelo y déjalo escrito en la propuesta.

### 2. Crear el cambio en OpenSpec
Id en kebab-case con verbo (`add-…`, `update-…`, `remove-…`):

```
openspec/changes/<id-del-cambio>/
├── proposal.md
├── design.md          (cuando hay decisiones técnicas relevantes)
├── tasks.md
└── specs/<capacidad>/spec.md
```

- **proposal.md:** por qué (problema y valor), ¿debe existir? (qué CU o REG lo justifica), qué cambia, fuera de alcance, riesgos y preguntas abiertas, impacto (specs, código, dependencias, licencias).
- **specs/…/spec.md**, en el formato que valida OpenSpec:
  - Encabezados de delta en inglés: `## ADDED Requirements`, `## MODIFIED Requirements`, `## REMOVED Requirements`.
  - Cada requisito: `### Requirement: <nombre>` y una frase con **MUST** o **SHALL** en inglés (el validador lo exige, aunque el resto vaya en español). Cita los REG/CU/REQ que implementa.
  - Cada requisito con al menos un `#### Scenario: COMP-### <nombre>` y viñetas `- **WHEN** …`, `- **THEN** …`, `- **AND** …`. El ID COMP del escenario es el que citan las pruebas; nunca se reutiliza.
  - En MODIFIED, copia el requisito completo con su texto nuevo.
- **design.md:** contexto, objetivos y no objetivos, decisiones numeradas (D1, D2…) con alternativa descartada, modelo de datos, seguridad, riesgos con mitigación y preguntas abiertas. Si una decisión es duradera, créala también como ADR.
- **tasks.md:** bloques con casillas `- [ ] 1.1 …`, tareas pequeñas y ordenadas, con pruebas por cada grupo de escenarios y un cierre con revisión contra la spec y archivo del cambio.
- Si falta una regla de negocio, no la inventes: crea su definición `borrador` con `pregunta:` y refléjala en las preguntas abiertas.

### 3. Checklist para módulos de Odoo
La spec y el diseño de un módulo Odoo deben cubrir:
- **Modelos:** nuevos o heredados, campos y tipos, calculados, restricciones. Preferir extender modelos estándar antes que crear modelos paralelos.
- **Reglas de negocio:** estados, transiciones, validaciones y cálculos, cada una con escenario.
- **Vistas y menús:** formularios, listas, filtros, acciones y quién ve cada cosa.
- **Seguridad:** grupos, permisos de acceso, reglas de registro y multiempresa. Nunca `sudo()` para saltarse permisos en acciones de negocio.
- **Integraciones:** qué entra y sale, canal, frecuencia y qué pasa si falla. Escribir siempre por el ORM o la API, nunca directo en la base.
- **Localización Ecuador** cuando aplique (SRI, retenciones, facturación electrónica).
- **Criterios de aceptación** verificables que serán pruebas automatizadas (y tours para flujos de interfaz).
- **Fuera de alcance** y **efecto en la próxima migración de versión** de cada desarrollo a medida.
- **Nombres de módulo.** Para Odoo, aplica la convención de nombres técnicos de la skill `odoo-versiones-ramas`. Conserva el prefijo vigente del repositorio o de la suite, como `manex_` para módulos nuevos de Manexware o `cgn_` cuando corresponda a la suite. Si hay duda sobre el prefijo, pregunta.

### 4. Validar la especificación
- Con CLI: `openspec validate <id-del-cambio> --strict` hasta que quede válido.
- Sin CLI: revisar encabezados de delta, MUST/SHALL en cada requisito y al menos un escenario por requisito.
- Si el repositorio tiene `docs/`: `python scripts/validar_defs.py docs openspec` (IDs únicos, estados válidos, enlaces existentes, incluidos los COMP de los escenarios).
- Los comandos de OpenSpec cambian entre versiones; ante la duda, la documentación de la versión instalada (https://github.com/Fission-AI/OpenSpec).

### 5. Implementar desde la spec (también con agentes de IA)
- Tarea por tarea según `tasks.md`, marcando cada casilla al terminarla.
- Cada prueba cita el ID del comportamiento que verifica. En Odoo, en el docstring del test en `tests/`: `"""COMP-031: ..."""`.
- Revisar críticamente lo que genere un agente: uso del ORM, seguridad, que no duplique lo estándar.

### 6. Puerta humana
Antes de declarar terminado, entrega:
- Requisitos y COMP cubiertos y las pruebas que los verifican (pasando).
- Lo que no se pudo verificar y por qué.
- Decisiones tomadas que requieren aprobación humana.
No marques nada como `activa` por tu cuenta si cambia una regla de negocio: déjalo en `borrador` para el responsable.

### 7. Ciclo de vuelta y archivo
- Si cambió una regla: actualiza su archivo y lista los comportamientos y pruebas afectados.
- Si cambió el diseño: actualiza la sección arc42 o crea un ADR.
- Si algo queda obsoleto: cámbialo a `retirada` con `reemplazada_por:` (o `## REMOVED Requirements` en OpenSpec); no lo borres.
- Archiva el cambio con OpenSpec para que sus deltas pasen a `openspec/specs/` como nueva verdad.
- Resume el cierre: IDs creados, modificados y retirados, y preguntas pendientes.

## Cuando un agente falla
Antes de corregir el código, revisa si las specs y definiciones que leyó estaban vigentes y eran coherentes entre sí. Muchas fallas son de la fuente de verdad, no del código.

## Entrega a Manuel
- Si no se escribe directo en su repositorio, entrega los archivos en su estructura de carpetas (zip con `openspec/changes/<id>/…` y, si aplica, `docs/…`), indicando si pasó la validación estricta.
- Resume en pocas líneas: requisitos y escenarios cubiertos, decisiones de diseño clave y preguntas abiertas que debe resolver antes de aplicar el cambio.
