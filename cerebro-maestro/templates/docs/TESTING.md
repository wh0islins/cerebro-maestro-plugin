<!-- docs-init: generado {{fecha}} @ {{commit}} -->
# Pruebas — {{proyecto}}

## 01 Propósito
Qué hay que comprobar antes de dar un cambio por terminado o desplegarlo.

## 02 Tests automáticos
{{herramienta, dónde viven y cómo se corren. Si no hay: "No hay tests automáticos todavía." y saltar a 03}}

| Qué cubre | Archivo | Comando |
|---|---|---|

## 03 Checklist antes de desplegar
- [ ] El build pasa: `{{comando de build}}`
- [ ] El linter pasa: `{{comando de lint}}`
- [ ] Los tests pasan: `{{comando de test}}`
{{- [ ] una línea por flujo crítico que hay que probar a mano: "iniciar sesión como X", "crear Y y verlo en Z"}}

## 04 Datos de prueba
{{dónde hay datos de prueba o seeds; nunca usar datos reales de clientes para probar}}

## 05 Qué falta cubrir
{{flujos críticos sin test, en orden de riesgo}}
