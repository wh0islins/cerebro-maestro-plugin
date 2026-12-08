---
description: Pinta todo el vault como una nube de partículas (un punto por nota) que se reordena en rueda, clusters, ribbon, barras y grid, para ver en qué se va tu pensamiento.
argument-hint: [ruta-del-vault]  (opcional: por defecto, la del Cerebro Maestro)
allowed-tools: Bash(node:*), Bash(grep:*), Read
---

Vas a generar el **mapa de partículas** del vault: una página local donde cada nota es
un punto verde sobre negro y se puede reordenar por mes, semana, proyecto, tipo, fuente
o tag.

## Paso 1 — Ruta del vault

1. Si `$ARGUMENTS` trae una ruta, usa esa.
2. Si no, búscala en `~/.claude/CLAUDE.md` (la línea del Cerebro Maestro con la ruta del
   vault).
3. Si tampoco aparece, usa `~/Desktop/Cerebro-Maestro`.

## Paso 2 — Generar y abrir

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/particulas.mjs" "<ruta-del-vault>"
```

El script:
- Recorre las notas `.md` del vault. Salta las carpetas ocultas y las plantillas.
- Saca de cada nota **solo metadatos**: título, carpeta, proyecto, tipo, fecha y tags.
  Nunca lee ni copia el cuerpo de la nota.
- Escribe `<vault>/.cerebro-maestro/particulas.html` y `particulas.json` (un registro
  por nota), y abre la página en el navegador.

Opciones: `--out <archivo.html>` para guardarla en otro lado, `--no-open` para no abrirla.

## Paso 3 — Contarle al usuario

En 3-4 líneas: cuántas notas y qué rango de fechas, los proyectos con más notas (sale
en la salida del script) y la ruta de la página. Recuérdale:
- Clic en un punto abre la nota en Obsidian.
- Teclas `1`–`5` cambian de forma, `esc` limpia el resaltado.
- Para actualizarla, vuelve a correr `/cerebro-mapa`. La página es una foto del vault
  al momento de generarla.

## Reglas

- **No edites el vault.** Lo único que se escribe es la carpeta `.cerebro-maestro/`.
- **No publiques la página** (ni Artifact ni hosting): lleva los títulos de todas las
  notas. Es para abrirla local.
