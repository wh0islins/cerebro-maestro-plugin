# Changelog

## 1.1.0 — 2026-11-04
- Nuevo comando `/docs-init`: genera o audita el kit de docs para agentes de un repo
  (`AGENTS.md`, `docs/ARCHITECTURE`, `SECURITY`, `TESTING`, `DESIGN_SYSTEM`, `PRD`,
  `.env.example`) según el tipo de proyecto.
- Plantillas en `cerebro-maestro/templates/docs/`.
- El skill `cerebro-maestro` lee el `AGENTS.md` del repo y ofrece `/docs-init` si falta.

## 1.0.0
- Comando `/cerebro-init` y skill `cerebro-maestro`.
