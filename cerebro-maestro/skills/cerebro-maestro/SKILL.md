---
name: cerebro-maestro
description: Como trabajar con el vault Cerebro Maestro como fuente unica de verdad y mantener memoria persistente. Usar al empezar cualquier proyecto que tenga un vault Obsidian de Cerebro Maestro, antes de leer o modificar codigo, y cuando aparezca un hecho estable que valga la pena recordar.
---

# Cerebro Maestro — forma de trabajo

El usuario mantiene un **vault de Obsidian** que es la **fuente unica de verdad**.
Manda sobre la auto-memoria de Claude Code y sobre cualquier suposicion.

## Antes de trabajar un proyecto

1. Abre la nota del proyecto en `proyectos/<nombre>/` dentro del vault.
2. Lee **primero la seccion `## Pendientes`** — ahi esta lo que importa ahora.
3. Lee las reglas en `permanent/` — aplican a todos los proyectos.
4. Si el vault contradice el codigo o tu memoria, **gana el vault**; si el vault
   contradice la realidad del codigo, dilo en vez de asumir.
5. Lee el `AGENTS.md` del repo (y `docs/` si existe): ahi estan los comandos y las
   reglas que tocan codigo. Si el repo es propio y no tiene `AGENTS.md` util (falta o
   solo trae el bloque autogenerado del framework), **ofrece** correr `/docs-init`;
   no lo corras sin que el usuario diga que si.

## Estructura del vault

```
<vault>/
├── permanent/            # reglas globales (mandan sobre todo)
├── proyectos/
│   └── <nombre>/         # una carpeta por proyecto
│       └── <nombre>.md   # Pendientes primero, luego Contexto/Decisiones/Enlaces
```

## Escribir notas en el vault

Para el formato de Obsidian usa los skills del plugin (vienen de
[kepano/obsidian-skills](https://github.com/kepano/obsidian-skills), adaptados):

| Qué vas a hacer | Skill / comando |
|---|---|
| Crear o editar una nota `.md` (wikilinks, propiedades, callouts, embeds) | `obsidian-markdown` |
| Una vista que liste notas sola (tabla, tarjetas, kanban) | `obsidian-bases` |
| Un mapa visual de un sistema o proyecto | `json-canvas` |
| Conectar una nota nueva con lo que ya existe | `/enlazar <nota>` |

### Lo que tomamos de la bóveda de kepano (y lo que no)

kepano (CEO de Obsidian) organiza su bóveda con pocas carpetas y mucha propiedad: cada nota
dice a qué **categoría** pertenece con un enlace (`categories: ["[[Projects]]"]`) y cada nota
de categoría embebe una base que la lista sola. Su equivalente aquí:

| kepano | Cerebro Maestro |
|---|---|
| `Categories/Projects.md` + `Projects.base` | `proyectos/<nombre>/<nombre>.md` (nota del proyecto) |
| `Clippings/` (lo que guardas de la web) | la carpeta donde el vault guarde ideas o recortes, si la tiene |
| `Templates/` | `templates/` del vault, si existe |
| `References/`, `Notes/`, `Daily/` | no se replican: `permanent/` y los proyectos cubren lo que importa |

Se adopta:
- **Enlaces dentro de propiedades** (entre comillas) para que la pertenencia cuente en el grafo.
- **Bases en vez de listas a mano** cuando una nota tiene que listar otras.
- **Plantillas por tipo de nota** antes que estructura inventada.
- **Primera mención enlazada** y fechas `AAAA-MM-DD`.

No se adopta:
- **Reorganizar carpetas** del vault a su esquema: la estructura `permanent/` + `proyectos/` manda.
- **Enlaces a notas que no existen** (kepano los usa como "notas futuras"): aquí ensucian el
  grafo. Solo si el usuario lo pide.
- **Nombres en inglés** (`categories`, `status`): se usan los del vault.
- El tema visual y los plugins de la bóveda: eso es gusto de cada uno.

## Memoria persistente (auto-memoria de Claude Code)

Claude Code guarda hechos estables en archivos de memoria propios. Reglas:

- Guarda solo lo **no derivable del codigo ni del git**: preferencias del usuario,
  decisiones de negocio, contexto de proyecto que no vive en el repo.
- Un hecho por archivo, con frontmatter y un `MEMORY.md` como indice de una linea.
- Convierte fechas relativas a absolutas ("la semana pasada" -> fecha concreta).
- Antes de guardar, revisa si ya existe una nota que lo cubra: actualiza, no dupliques.
- **El vault manda sobre la auto-memoria.** Si algo esta en el vault, no lo repitas
  como memoria; apunta al vault.

## Que NO hacer

- No inventes datos ni reglas para "que funcione": si falta un dato, pidelo o dejalo vacio.
- No metas informacion personal del usuario en este skill ni en el plugin.
- No asumas que hace un proyecto por su nombre: explora la estructura real.
