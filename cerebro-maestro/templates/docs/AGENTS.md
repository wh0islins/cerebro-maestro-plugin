<!-- docs-init: generado {{fecha}} @ {{commit}} -->
# Instrucciones para agentes — {{proyecto}}

> Este archivo es la entrada única para cualquier agente (Claude Code, Cursor, Codex).
> `CLAUDE.md` solo contiene `@AGENTS.md`: no dupliques contenido allá.

## 01 Propósito
{{qué es el proyecto en 2-3 líneas, quién lo usa y en qué estado está: producción / en desarrollo / en pausa}}

## 02 Antes de empezar
Lee en este orden:
- [ ] Nota del proyecto en el vault Cerebro Maestro: `proyectos/{{carpeta}}/{{nota}}.md` (sección **Pendientes** primero)
- [ ] Reglas globales del vault: `permanent/`
{{- [ ] docs/ARCHITECTURE.md — si existe}}
{{- [ ] docs/SECURITY.md — si existe}}
{{- [ ] docs/DESIGN_SYSTEM.md — antes de tocar UI}}
{{- [ ] docs/TESTING.md — antes de desplegar}}

El vault guarda el **contexto de negocio**. Las reglas que tocan código están escritas
abajo, porque no todos los agentes pueden abrir el vault.

## 03 Comandos
| Para qué | Comando |
|---|---|
{{una fila por script real de package.json / Makefile / pyproject; nada inventado}}

## 04 Reglas del código
{{reglas concretas que un agente debe cumplir al editar: "nunca X sobre la tabla Y", "Z escribe en producción". Solo reglas reales sacadas del código, del vault o del usuario}}
- [ ] Si cambias la estructura de carpetas, el stack o una integración, actualiza {{`docs/ARCHITECTURE.md` si existe; si no, este archivo}} en el mismo cambio.
- [ ] Nunca escribas valores de llaves o secretos en el código ni en los docs: solo nombres de variables (ver `.env.example`).

## 05 Carpetas delicadas
| Ruta | Por qué |
|---|---|
{{carpetas que escriben en producción, migraciones, datos reales, código generado que no se edita a mano}}

## 06 Estilo de código
{{máximo ~10 líneas: lenguaje, formato/linter, nombres de archivos y componentes, patrones que ya usa el repo. Si no cabe, crear docs/CODE_STYLE.md y enlazarlo aquí}}

## 07 Deploy
{{dónde vive (Vercel / Fly / Railway / local), cómo se publica, qué revisar antes y cualquier condición no obvia (autor del commit, cuenta, rama). Si existe docs/ARCHITECTURE.md, enlazar su sección de deploy}}
