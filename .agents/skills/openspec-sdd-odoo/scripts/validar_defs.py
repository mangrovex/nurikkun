#!/usr/bin/env python3
"""Valida la fuente de verdad: IDs únicos, estados válidos y enlaces existentes.

Lee las definiciones con frontmatter de la carpeta docs y, si se indica, los
escenarios COMP de las specs de OpenSpec (líneas "#### Scenario: COMP-### ...").

Uso: python validar_defs.py [carpeta_docs] [carpeta_openspec]
     (por defecto: docs y openspec, si existen)
Sale con código 1 si hay errores.
"""
import re
import sys
from pathlib import Path

ESTADOS = {"borrador", "activa", "retirada"}
ID_RE = re.compile(r"^(ACT|CU|REC|REG|REQ|COMP|BLQ|ADR)-\d{3,}$")
ESCENARIO_RE = re.compile(r"^####\s+Scenario:\s+(COMP-\d{3,})\b")


def leer_frontmatter(texto):
    if not texto.startswith("---"):
        return None
    fin = texto.find("\n---", 3)
    if fin == -1:
        return None
    datos = {}
    for linea in texto[3:fin].splitlines():
        if ":" not in linea:
            continue
        clave, valor = linea.split(":", 1)
        valor = valor.split("#", 1)[0].strip()
        if valor.startswith("[") and valor.endswith("]"):
            valor = [v.strip() for v in valor[1:-1].split(",") if v.strip()]
        datos[clave.strip()] = valor
    return datos


def main():
    raiz = Path(sys.argv[1] if len(sys.argv) > 1 else "docs")
    raiz_spec = Path(sys.argv[2] if len(sys.argv) > 2 else "openspec")
    if not raiz.is_dir() and not raiz_spec.is_dir():
        print(f"No existe la carpeta {raiz} ni {raiz_spec}")
        return 1

    defs, errores, avisos = {}, [], []

    if raiz.is_dir():
        for archivo in sorted(raiz.rglob("*.md")):
            fm = leer_frontmatter(archivo.read_text(encoding="utf-8"))
            if not fm or "id" not in fm:
                continue
            id_ = fm["id"]
            if not ID_RE.match(id_):
                errores.append(f"{archivo}: ID con formato inválido '{id_}'")
            if id_ in defs:
                errores.append(f"{archivo}: ID duplicado {id_} (también en {defs[id_][0]})")
            defs[id_] = (archivo, fm)
            estado = fm.get("estado", "")
            if estado not in ESTADOS:
                errores.append(f"{archivo}: estado inválido '{estado}'")
            if fm.get("pregunta"):
                avisos.append(f"{id_}: pregunta abierta -> {fm['pregunta']}")

    # Escenarios COMP vigentes en openspec/specs (no en changes: son propuestas)
    specs_vigentes = raiz_spec / "specs"
    if specs_vigentes.is_dir():
        for archivo in sorted(specs_vigentes.rglob("spec.md")):
            for linea in archivo.read_text(encoding="utf-8").splitlines():
                m = ESCENARIO_RE.match(linea.strip())
                if not m:
                    continue
                id_ = m.group(1)
                if id_ in defs:
                    errores.append(f"{archivo}: ID duplicado {id_} (también en {defs[id_][0]})")
                defs[id_] = (archivo, {"estado": "activa"})

    # Escenarios COMP propuestos en openspec/changes: solo se revisa que no choquen
    cambios = raiz_spec / "changes"
    if cambios.is_dir():
        vistos = {}
        for archivo in sorted(cambios.rglob("spec.md")):
            if "archive" in archivo.parts:
                continue
            for linea in archivo.read_text(encoding="utf-8").splitlines():
                m = ESCENARIO_RE.match(linea.strip())
                if not m:
                    continue
                id_ = m.group(1)
                if id_ in vistos and vistos[id_] != archivo:
                    errores.append(f"{archivo}: ID {id_} propuesto también en {vistos[id_]}")
                vistos[id_] = archivo
        for id_, archivo in vistos.items():
            if id_ not in defs:
                defs[id_] = (archivo, {"estado": "borrador"})

    for id_, (archivo, fm) in defs.items():
        enlaces = fm.get("enlaces") or []
        if isinstance(enlaces, str):
            enlaces = [enlaces]
        for destino in enlaces:
            if destino not in defs:
                errores.append(f"{archivo}: enlace roto a {destino}")
            elif fm.get("estado") == "activa" and defs[destino][1].get("estado") == "retirada":
                avisos.append(f"{id_} (activa) enlaza a {destino} (retirada)")
        reemplazo = fm.get("reemplazada_por")
        if fm.get("estado") == "retirada" and reemplazo and reemplazo not in defs:
            errores.append(f"{archivo}: reemplazada_por apunta a {reemplazo}, que no existe")

    for a in avisos:
        print("AVISO ", a)
    for e in errores:
        print("ERROR ", e)
    print(f"\n{len(defs)} definiciones, {len(errores)} errores, {len(avisos)} avisos")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
