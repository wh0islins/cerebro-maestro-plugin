---
description: Enlaza una nota del vault con los proyectos, reglas y conceptos que ya existen (wikilinks y backlinks). Muestra el cambio antes de escribir.
argument-hint: <nota> [ver]   (ruta o nombre de la nota; "ver" = solo proponer, no escribir)
allowed-tools: Bash(python3:*), Bash(find:*), Bash(ls:*), Bash(grep:*), Read, Edit
---

Vas a conectar una nota del **Cerebro Maestro** con lo que ya existe en el vault, para que
no quede suelta en el grafo. Sigue el skill `obsidian-markdown` (sección "En el Cerebro
Maestro") para el formato.

## Paso 1 — Ubicar el vault y la nota

- El vault es la ruta del bloque "Cerebro Maestro" de `~/.claude/CLAUDE.md`. Si no está,
  pregúntala.
- La nota viene en `$ARGUMENTS`: una ruta, o un nombre que buscas con
  `find <vault> -name '<nombre>*.md' -not -path '*/.obsidian/*'`. Si hay varias, pregunta cuál.
- Si `$ARGUMENTS` trae `ver`, haz los pasos 1-4 y para: no escribas nada.

## Paso 2 — Ver qué existe y qué menciona la nota

El ayudante está en la carpeta del plugin: `${CLAUDE_PLUGIN_ROOT}/scripts/enlaces.py`. Si la
variable no se expande, búscalo con
`find ~/.claude/plugins -path '*cerebro-maestro/scripts/enlaces.py'`.

```bash
python3 -I <script> menciones <vault> <nota>    # notas existentes que la nota nombra sin enlazar
python3 -I <script> catalogo <vault>            # todo lo enlazable: proyecto | permanent | nota
```

Lee la nota completa. Usa `menciones` como punto de partida, no como verdad: descarta las
coincidencias que son una palabra común y no la nota (p. ej. "historial" no es la nota
`historial.md` de otro proyecto). Revisa también el `catalogo` (proyectos y `permanent/`
primero) buscando conceptos que la nota trata sin nombrarlos igual (una regla de
`permanent/` sobre ese tema, la nota de la herramienta que usa).

Sin python3: arma el catálogo con `find <vault> -name '*.md'` y busca las menciones con `grep -i`.

## Paso 3 — Decidir los enlaces

Por cada enlace candidato, quédate solo con los que **un lector agradecería**: el proyecto al
que pertenece, las reglas que aplican, las notas que explican lo que se menciona. Máximo
~8; mejor 4 buenos que 12 flojos.

1. **Dentro de la nota:**
   - Convierte la **primera mención** en `[[nota]]` o `[[nota|texto]]`. No toques bloques de
     código, citas textuales (transcripciones) ni URLs.
   - Si el vault usa propiedades, agrega o completa una lista `relacionado:` con los enlaces
     entre comillas: `relacionado: ["[[proyecto]]", "[[regla]]"]`. Si las notas vecinas usan
     otro nombre para eso, usa el suyo.
2. **Del otro lado (backlink a mano), solo donde aporta:** en la nota del proyecto
   (`proyectos/<x>/<x>.md`) agrega una línea `- [[nota]] — <qué es, en una frase>` bajo
   `## Enlaces` (o la sección equivalente que ya tenga). Si no existe esa sección, créala al
   final. **Nunca** escribas dentro de `## Pendientes` ni reordenes la nota. Los backlinks
   simples ya los muestra Obsidian solos: este paso es para que el proyecto *liste* la nota.

**Solo enlaces a notas que existen.** Nada de crear notas nuevas ni enlaces sin resolver
(salvo que el usuario lo pida).

## Paso 4 — Mostrar antes de escribir

Muestra, por archivo, el antes → después de cada línea que cambia y una frase de por qué
cada enlace. Si la nota la **reescribe otra herramienta** (lo dice una regla de
`permanent/` o la nota índice de su carpeta), avisa: los cambios dentro de esa nota se
pierden en la próxima reescritura; propón dejar los enlaces solo del otro lado.

Espera el ok del usuario, salvo que ya haya dicho que apliques sin preguntar.

## Paso 5 — Escribir y verificar

- Si la regla del vault lo pide (p. ej. abrir Obsidian para que sincronice), cúmplela antes
  de escribir.
- Aplica con Edit (cambios puntuales, nunca reescribas la nota entera).
- Verifica:
  ```bash
  python3 -I <script> verificar <vault> <nota> <notas-de-proyecto-tocadas>
  ```
  Debe decir `OK` en todas. Si hay un enlace roto o un wikilink sin comillas en
  propiedades, corrígelo.
- Cierra con 2-3 líneas: qué enlaces quedaron y dónde verlos en Obsidian (panel de
  backlinks de cada proyecto, vista de grafo local de la nota).
