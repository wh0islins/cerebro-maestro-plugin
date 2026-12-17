---
description: Genera o audita el kit de docs para agentes (AGENTS.md + docs/) de un repo, segun el tipo de proyecto y su nota en el vault.
argument-hint: [generar|audit] [ruta-del-repo]  (por defecto: generar, repo actual)
allowed-tools: Bash(git:*), Bash(gh repo view:*), Bash(ls:*), Bash(find:*), Bash(grep:*), Bash(test:*), Read, Glob, Grep, Write, Edit
---

Vas a armar (o auditar) el **kit de docs para agentes** de un repo: los documentos que
le dan a Claude Code, Cursor o Codex el contexto, las reglas y los limites del proyecto
sin que el usuario tenga que explicarlo cada vez.

Plantillas: `${CLAUDE_PLUGIN_ROOT}/templates/docs/`. Huecos:
- `{{...}}`: se llena con datos reales. Si el dato aplica pero no se conoce, va
  `<!-- TODO: falta X -->`.
- `{{- ...}}`: linea que se repite por cada elemento o se borra si no hay ninguno.
- Si una **seccion entera no aplica** (ej. "Carpetas delicadas" sin nada delicado), se
  borra completa. TODO es solo para datos que faltan, nunca para "no aplica".

## Reglas duras

- **Nada inventado.** Todo dato sale del repo, de la nota del vault o del usuario. Si
  falta, deja `<!-- TODO: falta X -->` y sigue.
- **Nunca valores de secretos.** Solo nombres de variables. No abras `.env`, `.env.local`
  ni similares: los nombres salen de `process.env.*`, `os.environ`, `.env.example` y
  configs. Si encuentras una llave escrita en el codigo, reporta archivo y linea, nunca
  el valor.
- **No pisar.** Si un doc ya existe, conserva su contenido (incluidos bloques
  autogenerados, como el que escribe `next dev` en AGENTS.md) y propone solo lo que
  falta, mostrando el diff. Escribe solo con el ok del usuario. Unica excepcion: un
  README que es el por defecto del framework (create-next-app, Vite, etc.) se reescribe.
- **Sin rutas de tu maquina.** En los docs, el vault se nombra relativo
  ("vault Cerebro Maestro → `proyectos/<nombre>/<nota>.md`"), nunca con ruta absoluta
  (`/Users/...`): filtra datos del equipo y es una ruta muerta para otros.
- **Sin enlaces rotos.** Solo se enlazan docs que existen o que se crean en esta corrida.
- **No duplicar.** `CLAUDE.md` contiene solo `@AGENTS.md`. Si ya tiene contenido, agrega
  esa linea y propone mover el resto a AGENTS.md.
- **El vault no se edita** sin ok explicito.
- **No commitear.** Deja los cambios en el arbol de trabajo para que el usuario revise.

## Paso 0 — Contexto

1. Repo: la ruta de `$ARGUMENTS` o el directorio actual. Modo: `generar` (por defecto)
   o `audit`.
2. Vault: busca la ruta del bloque "Cerebro Maestro" en `~/.claude/CLAUDE.md`. Ubica la
   nota del repo: si la carpeta del proyecto tiene una nota con el nombre del repo
   (ej. `proyectos/mi-cliente/mi-cliente-web.md`), esa; si no, la nota principal de la carpeta. Lee
   Pendientes, Contexto, Decisiones, cualquier mapa del sistema y las reglas de
   `permanent/`. Si no hay vault o no hay nota, sigue solo con el repo y dilo.
3. Si el repo es de un tercero (el remoto apunta a otro dueno y el usuario no es
   colaborador habitual) o un fork sin cambios propios: detente y dilo. No aplica.
4. Anota dos datos que cambian lo que se escribe:
   - **Publico o privado** (`gh repo view --json visibility`, o pregunta). En un repo
     publico, nada de datos de clientes, nombres internos ni pendientes de seguridad.
   - **Compartido**: hay commits de otras personas en los ultimos 90 dias. Si lo es, los
     docs se proponen por PR y no directo a main.

## Paso 1 — Leer el repo

Revisa, sin correr el proyecto:
- `package.json` / `pyproject.toml` / `requirements.txt` / `composer.json`: stack y scripts.
- Arbol de carpetas (dos niveles, sin `node_modules`, `.venv`, `dist`, `.next`).
- UI: componentes, `globals.css`, tema de Tailwind, tokens.
- Tests: `*.test.*`, `*.spec.*`, `tests/`, config de jest/vitest/playwright/pytest.
- Deploy: `vercel.json`, `.vercel/`, `fly.toml`, `railway.json`, `Dockerfile`,
  `.github/workflows/`.
- Base de datos: `supabase/migrations/`, `prisma/`, `.sql` sueltos.
- Variables de entorno (solo nombres) y `.env.example`.
- Docs actuales: README, AGENTS.md, CLAUDE.md, `docs/`, otros `.md` de la raiz.
- Actividad: `git log -1 --format=%cs` y commits de los ultimos 30 dias.
- Deploy: si publicar depende de algo no obvio (autor del commit, cuenta, rama), sale
  como regla en AGENTS.md.

## Paso 2 — Clasificar y proponer el set

Clasifica el repo en un tipo y aplica la matriz:

| Tipo | Que lleva |
|---|---|
| App en produccion (con clientes o usuarios reales) | base + ARCHITECTURE + SECURITY + TESTING (+ DESIGN_SYSTEM si tiene UI con marca) |
| Herramienta interna que ejecuta shell o toca datos reales | base + SECURITY (+ ARCHITECTURE si tiene varios modulos) |
| Proyecto nuevo o hacia producto publico | base + PRD + ARCHITECTURE |
| Web estatica / tema / pieza suelta | README + AGENTS.md corto (+ DESIGN_SYSTEM si se trabaja activamente) |
| Experimento | README + AGENTS.md corto |
| En pausa | AGENTS.md breve con el estado; lo demas al reactivar |
| Archivado | solo el aviso `ARCHIVADO.md` arriba del README |
| Vacio, fork o de terceros | nada |

**Base** = `README.md` + `AGENTS.md` (raiz) + `CLAUDE.md` (`@AGENTS.md`) + `.env.example`
(si hay variables). Los docs condicionales van en `docs/`. Donde haya AGENTS.md, siempre
va CLAUDE.md con `@AGENTS.md`.

Desempates y criterios:
- **Sin backend, base de datos ni auth** manda la fila "Web estatica", aunque este en
  produccion con usuarios.
- **"Se trabaja activamente"** = al menos un commit en los ultimos 30 dias, o la nota
  del vault dice que esta activo.
- **AGENTS.md corto** = solo las secciones 01 Proposito, 03 Comandos, 04 Reglas y
  07 Deploy de la plantilla.

No van por defecto: CODE_STYLE (va como seccion de AGENTS.md; archivo aparte solo si no
cabe en ~15 lineas), CONTRIBUTING, CODE_OF_CONDUCT y ADRs (las decisiones viven en el
vault). CHANGELOG y LICENSE solo en repos publicos con versiones. Si el repo es
compartido con otra persona, propon los docs por PR y no directo a main.

Muestra al usuario: tipo, por que, set propuesto y que docs ya existen. **Espera su ok
antes de escribir.**

## Paso 3 — Modo generar

Con el ok, por cada doc del set:
1. Parte de la plantilla y llena cada hueco con datos reales.
2. En AGENTS.md, escribe las **reglas que tocan codigo** (ej. "nunca upsert sobre la
   tabla X", "`scripts/` escribe en produccion") aunque vengan del vault: otros agentes
   no pueden abrir el vault. El contexto de negocio queda como enlace a la nota.
3. Si el vault ya tiene un mapa de arquitectura, usalo como fuente de ARCHITECTURE.md y
   propone (sin hacerlo) dejar en el vault solo un enlace, para tener una sola copia.
4. Llena la marca `<!-- docs-init: generado AAAA-MM-DD @ <commit corto> -->`. Va en la
   primera linea, o justo despues de un bloque autogenerado si el doc empieza con uno.
5. En el README existente agrega solo una seccion "Docs" con enlaces; no lo reescribas
   salvo que sea el README por defecto del framework.
6. `.env.example`: una linea `NOMBRE=` por variable, agrupadas y con un comentario de
   para que sirve. Sin valores. Si `.gitignore` ignora `.env*`, agrega `!.env.example`
   para que se versione.
7. DESIGN_SYSTEM: comprueba que lo declarado se use de verdad (ej. una fuente declarada
   en el tema que nunca se carga). Si no, anotalo como hallazgo, no como dato.
8. En las checklists de SECURITY y TESTING marca `[x]` solo lo que verificaste en el
   codigo y deja `[ ]` lo pendiente real.

Al final, lista los archivos creados o modificados y los TODO que quedaron.

## Paso 4 — Modo audit (solo lectura)

No escribe nada. Por cada doc del set que le toca al repo:

| Senal | Como se mide |
|---|---|
| Falta | el doc del set no existe |
| Vacio | AGENTS.md solo con el bloque autogenerado, README por defecto del framework |
| Stack | dependencias de ARCHITECTURE contra `package.json` |
| Comandos | comandos de AGENTS.md contra los scripts reales |
| Carpetas | carpetas listadas contra las que existen |
| Paleta | colores de DESIGN_SYSTEM contra los tokens |
| Variables | nombres en `.env.example` contra los usados en el codigo |
| Antiguedad | commits desde la marca `docs-init` (buscala en todo el archivo) que tocan archivos de los que habla el doc |
| Enlaces | rutas a docs o carpetas que no existen; rutas absolutas de la maquina |
| Secretos | credenciales escritas en archivos versionados: llaves (`sk-`, JWT `eyJ`, `service_role`, `ghp_`, `ntn_`/`secret_` de Notion, `AKIA`), PINs y contrasenas en claro. Mira sobre todo scripts de seed, import y set-passwords. Solo archivo y linea. Si ya se borraron pero siguen en el historial de git, dilo: hay que rotarlas |
| Red | servidores locales que escuchan sin fijar host `127.0.0.1` |

Entrega una tabla: doc · estado (🟢 al dia · 🟡 revisar · 🔴 falta o desactualizado) ·
motivo en una linea. Los hallazgos de secretos y red van primero, aparte. Cierra
preguntando que docs regenerar.
