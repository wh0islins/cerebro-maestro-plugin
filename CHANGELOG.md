# Changelog

## 1.2.0 — 2026-12-07
- Skills `obsidian-markdown`, `obsidian-bases` y `json-canvas`, tomados de
  [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) (MIT) con una sección
  "En el Cerebro Maestro" que manda: propiedades como las notas vecinas, fechas absolutas,
  enlaces entre comillas en propiedades y solo hacia notas que existen.
- Nuevo comando `/enlazar <nota>`: enlaza la primera mención de proyectos, reglas y
  conceptos existentes, agrega `relacionado:` y lista la nota en su proyecto; muestra el
  cambio antes de escribir y verifica enlaces.
- `scripts/enlaces.py` (solo lectura, sin dependencias): `catalogo`, `menciones`, `verificar`.
- Plantilla `templates/obsidian/relacionado.base` (notas relacionadas, de kepano).
- El skill `cerebro-maestro` explica qué se toma de la bóveda de kepano y qué no.

## 1.1.0 — 2026-11-04
- Nuevo comando `/docs-init`: genera o audita el kit de docs para agentes de un repo
  (`AGENTS.md`, `docs/ARCHITECTURE`, `SECURITY`, `TESTING`, `DESIGN_SYSTEM`, `PRD`,
  `.env.example`) según el tipo de proyecto.
- Plantillas en `cerebro-maestro/templates/docs/`.
- El skill `cerebro-maestro` lee el `AGENTS.md` del repo y ofrece `/docs-init` si falta.

## 1.0.0
- Comando `/cerebro-init` y skill `cerebro-maestro`.
