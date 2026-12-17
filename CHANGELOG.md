# Changelog

## 1.3.1 — 2026-12-17
- Archivo `LICENSE` (MIT): GitHub ya reconoce la licencia.
- Resumen en inglés al inicio del README.
- `/docs-init`: el ejemplo de nota usa un cliente genérico.

## 1.3.0 — 2026-12-07
- Nuevo comando `/cerebro-carga`: vista "Second Brain" de cómo se carga el cerebro al
  abrir una sesión. Cola de carga (siempre / por regla / a demanda) con líneas y tokens,
  grafo 3D de partículas por carpeta, vista de capas, mapa del `CLAUDE.md` contra su
  límite y auditoría tipada (límite de líneas, carga por sesión, huérfanas, links rotos,
  reglas duplicadas con gate 0.85 y revisión humana, notas con posibles claves).
- Script `cerebro-maestro/scripts/cerebro_carga.py` (Python, sin dependencias) y
  plantilla `cerebro-maestro/templates/carga/index.html` (Canvas 2D). El HTML no lleva el
  cuerpo de las notas y tapa claves.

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
