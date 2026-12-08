---
description: Muestra como se carga el cerebro al abrir una sesion (cola de carga, peso en lineas y tokens, grafo del vault) y audita CLAUDE.md largos, notas huerfanas, links rotos, reglas duplicadas y posibles claves.
argument-hint: [ruta-del-vault]  (opcional: por defecto, la del Cerebro Maestro)
allowed-tools: Bash(python3:*), Read
---

Vas a generar la vista **Second Brain** del vault: una página local, estilo centro de
mando, que muestra qué se carga cuando el usuario abre una sesión de Claude Code en este
repo, cuánto pesa cada archivo y qué está mal en el cerebro.

El patrón es **el código decide, el modelo no chatea**: todo sale de reglas deterministas
del script. No le pidas al modelo que juzgue nada; tú solo corres el script y resumes.

## Paso 1 — Ruta del vault

1. Si `$ARGUMENTS` trae una ruta, usa esa (`--vault <ruta>`).
2. Si no, no pases `--vault`: el script la busca en `~/.claude/CLAUDE.md`, luego en
   `$CEREBRO_VAULT` y luego en `~/Desktop/Cerebro-Maestro`.

## Paso 2 — Generar y abrir

Desde el repo donde está trabajando el usuario (la cola de carga depende del repo):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cerebro_carga.py" [--vault <ruta>]
```

El script:
- Recorre las notas `.md` del vault. Salta carpetas ocultas, `graphify/` y, por
  defecto, `chats/` (`--incluir-chats` para meterlas).
- Saca nodos (notas) y aristas (`[[links]]` y rutas citadas en `CLAUDE.md`/`AGENTS.md`).
- Arma la **cola de carga**: lo que Claude Code carga siempre (`~/.claude/CLAUDE.md`,
  `CLAUDE.md` del repo y de sus carpetas padre, imports con `@`, `MEMORY.md`), lo que
  carga por regla del Cerebro Maestro (`CLAUDE.md` del vault y la nota del proyecto) y lo
  que queda a demanda (`permanent/` y las descripciones de los skills).
- Audita con respuestas tipadas (Bool/Score) y gate 0.85: CLAUDE.md o nota de proyecto
  por encima del límite (`--limite`, 200 por defecto), carga por sesión, notas
  huérfanas, links rotos, reglas duplicadas (las parecidas pero por debajo de 0.85 van a
  revisión humana) y notas con posibles claves.
- Escribe `<vault>/.cerebro-maestro/carga.html` y la abre en el navegador.

Opciones: `--repo <ruta>` (otro repo), `--proyecto <nombre>` (si la carpeta del repo no
coincide con `proyectos/<nombre>/`), `--out <archivo.html>`, `--no-open`, `--json`
(resumen en JSON).

## Paso 3 — Contarle al usuario

En 4-6 líneas, con los datos de la salida del script:
- Cuántas notas y links, y la ruta de la página.
- Cuántos tokens pesa la carga al iniciar sesión y cuál es el archivo más pesado.
- Los chequeos que no salieron `ok`, con su número (ej. "212 links rotos",
  "`central.md` 375/200 líneas").
- Si hay notas con posibles claves, dilo y recomienda moverlas a un gestor de
  contraseñas. **Nunca** abras esas notas para mostrar el valor.

No arregles nada por tu cuenta: propón y espera el ok.

## Reglas

- **No edites el vault.** Lo único que se escribe es `.cerebro-maestro/carga.html`.
- **No publiques la página** (ni Artifact ni hosting): lleva rutas y títulos de todas las
  notas. Es para abrirla local.
- El HTML nunca lleva el cuerpo de las notas: solo rutas, títulos, frontmatter básico,
  conteos y links, con las claves tapadas.
