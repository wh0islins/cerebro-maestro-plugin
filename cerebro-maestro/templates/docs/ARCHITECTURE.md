<!-- docs-init: generado {{fecha}} @ {{commit}} -->
# Arquitectura — {{proyecto}}

## 01 Propósito
Cómo está armado el sistema, para que un agente sepa dónde va cada cambio sin romper
los patrones existentes.

## 02 Diagrama
```
{{cliente → frontend → backend/API → base de datos / servicios externos, solo con piezas que existen}}
```

## 03 Stack
| Capa | Tecnología | Versión |
|---|---|---|
{{sacado de package.json / requirements / config real}}

## 04 Estructura de carpetas
```
{{árbol de primer y segundo nivel con una línea por carpeta}}
```

## 05 Flujo de datos
{{cómo entra, se transforma y se guarda la información en los 2-3 flujos principales}}

## 06 Base de datos
{{motor, dónde viven las migraciones, convención de nombres, tablas clave. Omitir si no hay BD}}

## 07 Integraciones
| Servicio | Para qué | Variable(s) de entorno |
|---|---|---|
{{solo NOMBRES de variables, nunca valores}}

## 08 Deploy y operación
- [ ] Dónde vive: {{plataforma}}
- [ ] Cómo se publica: {{push a main / comando / manual}}
- [ ] Tareas programadas: {{crons, workflows, webhooks}}
- [ ] Monitoreo: {{uptime, logs, alertas}}

## 09 Escalabilidad y límites conocidos
{{límites reales detectados; si no hay datos, TODO}}
