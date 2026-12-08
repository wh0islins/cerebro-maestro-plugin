---
name: obsidian-markdown
description: Escribir y editar notas de Obsidian (Obsidian Flavored Markdown) con wikilinks, embeds, callouts y propiedades, siguiendo las convenciones del Cerebro Maestro. Usar al crear o editar cualquier .md del vault, o cuando se hable de wikilinks, callouts, frontmatter, propiedades, tags, embeds o notas de Obsidian.
---

> Basado en `obsidian-markdown` de [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills)
> (MIT, © Steph Ango). Adaptado al Cerebro Maestro: la sección de abajo manda sobre el resto.

## En el Cerebro Maestro (manda sobre lo demás)

Antes de escribir, lee `permanent/` del vault: sus reglas ganan sobre este skill.

- **Copia el estilo de las notas vecinas.** Mira 2-3 notas de la misma carpeta antes de
  inventar propiedades. Si el vault usa `tipo`, `estado`, `fecha`, no metas `type`,
  `status`, `date`. Si existe una plantilla en `templates/` para ese tipo de nota, parte de ella.
- **Fechas absolutas** `AAAA-MM-DD`, en propiedades y en el texto ("el martes" → `2026-12-08`).
- **Enlaces en propiedades, siempre entre comillas:** `relacionado: ["[[mi-proyecto]]", "[[regla-x]]"]`.
  Así cuentan en el grafo y en los backlinks. Sin comillas, YAML lo lee como lista anidada.
- **Enlaza solo a lo que existe.** Antes de escribir `[[X]]`, comprueba que hay un archivo
  `X.md` (o `X` con su extensión) en el vault. kepano deja enlaces sin resolver a propósito
  como "notas futuras"; aquí no, salvo que el usuario lo pida: ensucian el grafo y al hacer
  clic crean notas vacías.
- **Enlaza la primera mención**, no todas. `[[nota|texto]]` cuando el nombre de archivo no
  encaja en la frase.
- **Notas de proyecto** (`proyectos/<nombre>/<nombre>.md`): `## Pendientes` va primero,
  siempre. No reordenes secciones de notas que no creaste.
- **Nombres de archivo** como los del vault (p. ej. `2026-12-07-titulo-corto.md` en minúsculas
  con guiones); el título legible va en el `# H1`.
- **Notas que genera otra herramienta.** Si una regla de `permanent/` o la nota índice de la
  carpeta dice que una app reescribe esas notas, no las edites a mano sin avisar: el cambio
  se pierde en la próxima reescritura.
- Para conectar una nota con lo que ya existe, usa el comando `/enlazar`. Para comprobar que
  no quedaron enlaces rotos: `python3 -I <plugin>/scripts/enlaces.py verificar <vault> <nota>`.

---

# Obsidian Flavored Markdown Skill

Create and edit valid Obsidian Flavored Markdown. Obsidian extends CommonMark and GFM with wikilinks, embeds, callouts, properties, comments, and other syntax. This skill covers only Obsidian-specific extensions -- standard Markdown (headings, bold, italic, lists, quotes, code blocks, tables) is assumed knowledge.

## Workflow: Creating an Obsidian Note

1. **Add frontmatter** with properties (title, tags, aliases) at the top of the file. See [PROPERTIES.md](references/PROPERTIES.md) for all property types.
2. **Write content** using standard Markdown for structure, plus Obsidian-specific syntax below.
3. **Link related notes** using wikilinks (`[[Note]]`) for internal vault connections, or standard Markdown links for external URLs.
4. **Embed content** from other notes, images, or PDFs using the `![[embed]]` syntax. See [EMBEDS.md](references/EMBEDS.md) for all embed types.
5. **Add callouts** for highlighted information using `> [!type]` syntax. See [CALLOUTS.md](references/CALLOUTS.md) for all callout types.
6. **Verify** the note renders correctly in Obsidian's reading view.

> When choosing between wikilinks and Markdown links: use `[[wikilinks]]` for notes within the vault (Obsidian tracks renames automatically) and `[text](url)` for external URLs only.

## Internal Links (Wikilinks)

```markdown
[[Note Name]]                          Link to note
[[Note Name|Display Text]]             Custom display text
[[Note Name#Heading]]                  Link to heading
[[Note Name#^block-id]]                Link to block
[[#Heading in same note]]              Same-note heading link
```
Inside Markdown tables, escape wikilink alias pipes as `[[Note\|Alias]]` so the alias separator is not parsed as a table cell delimiter. When a table follows a paragraph, leave a blank line above it, or it renders as plain text.

Links resolve by file name, not by the `aliases` property. A bare `[[Alias]]` stays unresolved; write `[[Note|Alias]]` to show an alias.

Define a block ID by appending `^block-id` to any paragraph:

```markdown
This paragraph can be linked to. ^my-block-id
```

For lists and quotes, place the block ID on a separate line after the block:

```markdown
> A quote block

^quote-id
```

## Embeds

Prefix any wikilink with `!` to embed its content inline:

```markdown
![[Note Name]]                         Embed full note
![[Note Name#Heading]]                 Embed section
![[image.png]]                         Embed image
![[image.png|300]]                     Embed image with width
![[document.pdf#page=3]]               Embed PDF page
```

See [EMBEDS.md](references/EMBEDS.md) for audio, video, search embeds, and external images.

## Callouts

```markdown
> [!note]
> Basic callout.

> [!warning] Custom Title
> Callout with a custom title.

> [!faq]- Collapsed by default
> Foldable callout (- collapsed, + expanded).
```

Common types: `note`, `tip`, `warning`, `info`, `example`, `quote`, `bug`, `danger`, `success`, `failure`, `question`, `abstract`, `todo`.

See [CALLOUTS.md](references/CALLOUTS.md) for the full list with aliases, nesting, and custom CSS callouts.

## Properties (Frontmatter)

```yaml
---
title: My Note
date: 2024-01-15
tags:
  - project
  - active
aliases:
  - Alternative Name
cssclasses:
  - custom-class
---
```

Default properties: `tags` (searchable labels), `aliases` (alternative names offered in link suggestions; links still use the file name), `cssclasses` (CSS classes for styling).

See [PROPERTIES.md](references/PROPERTIES.md) for all property types, tag syntax rules, and advanced usage.

## Tags

```markdown
#tag                    Inline tag
#nested/tag             Nested tag with hierarchy
```

Tags can contain letters, numbers, underscores, hyphens, and forward slashes, but must include at least one non-numerical character (`#1984` is invalid, `#1984book` is valid). A space ends a tag, so `#my tag` is the tag `#my`. Tags can also be defined in frontmatter under the `tags` property.

## Comments

```markdown
This is visible %%but this is hidden%% text.

%%
This entire block is hidden in reading view.
%%
```

## Obsidian-Specific Formatting

```markdown
==Highlighted text==                   Highlight syntax
==🔴Highlighted text==                 Colored highlight (Obsidian 1.14.1 and later)
```

A colored highlight starts with 🔴, 🟠, 🟡, 🟢, 🔵 or 🟣 (or the matching square) right after `==`. Other emoji stay as text.

## Math (LaTeX)

```markdown
Inline: $e^{i\pi} + 1 = 0$

Block:
$$
\frac{a}{b} = c
$$
```

## Diagrams (Mermaid)

````markdown
```mermaid
graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Do this]
    B -->|No| D[Do that]
```
````

To link Mermaid nodes to Obsidian notes, add `class NodeName internal-link;`.

## Footnotes

```markdown
Text with a footnote[^1].

[^1]: Footnote content.

Inline footnote.^[This is inline.]
```

## Complete Example

````markdown
---
title: Project Alpha
date: 2024-01-15
tags:
  - project
  - active
status: in-progress
---

# Project Alpha

This project aims to [[improve workflow]] using modern techniques.

> [!important] Key Deadline
> The first milestone is due on ==January 30th==.

## Tasks

- [x] Initial planning
- [ ] Development phase
  - [ ] Backend implementation
  - [ ] Frontend design

## Notes

The algorithm uses $O(n \log n)$ sorting. See [[Algorithm Notes#Sorting]] for details.

![[Architecture Diagram.png|600]]

Reviewed in [[Meeting Notes 2024-01-10#Decisions]].
````

## References

- [Obsidian Flavored Markdown](https://help.obsidian.md/obsidian-flavored-markdown)
- [Internal links](https://help.obsidian.md/links)
- [Embed files](https://help.obsidian.md/embeds)
- [Callouts](https://help.obsidian.md/callouts)
- [Properties](https://help.obsidian.md/properties)
