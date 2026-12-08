# 🧠 Cerebro Maestro — plugin para Claude Code

> Convierte un vault de Obsidian en la **fuente única de verdad** de tu trabajo, y
> haz que Claude Code lo consulte siempre antes de tocar nada.

La mayoría de la gente le repite el mismo contexto a la IA una y otra vez: qué hace
cada proyecto, qué quedó pendiente, qué reglas seguir. **Cerebro Maestro** rompe eso:
tú escribes tu contexto una vez en Obsidian y Claude lo lee solo, en el orden correcto,
antes de trabajar.

Es una **plantilla vacía**. No trae datos de nadie: tú lo llenas con lo tuyo.

---

## ✨ Qué puedes lograr con esto

- **Un cerebro central, no memoria dispersa.** Todos tus proyectos viven en un solo
  vault de Obsidian. Claude lee de ahí en vez de adivinar.
- **"Pendientes primero" automático.** Cada proyecto tiene su lista de pendientes y
  Claude la lee *antes* que cualquier otra cosa, así arranca por lo que importa hoy.
- **Reglas globales que siempre se respetan.** Lo que pongas en `permanent/` aplica a
  todos tus proyectos, sin recordárselo cada vez.
- **El vault manda.** Si tu contexto contradice una suposición de la IA, gana el vault.
  Menos alucinaciones, menos "invento un dato para que funcione".
- **Memoria persistente ordenada.** Claude guarda hechos estables (decisiones,
  preferencias, contexto de negocio) que no viven en el código, sin duplicar.
- **Cada repo se explica solo.** `/docs-init` le arma a cada proyecto su kit de docs
  para agentes (`AGENTS.md` + `docs/`), según qué tipo de proyecto es, sin inventar datos.
- **Notas bien hechas y conectadas.** Claude escribe con el formato real de Obsidian
  (wikilinks, propiedades, bases, canvas) gracias a los skills de kepano, el CEO de
  Obsidian, y `/enlazar` conecta cada nota nueva con los proyectos y reglas que ya tienes,
  para que nada quede suelto en el grafo.
- **Ves tu propio pensamiento.** `/cerebro-mapa` pinta cada nota como una partícula y
  la reordena en rueda por semana o mes, clusters por proyecto, ribbon en el tiempo y
  barras por tipo. Ves a qué proyecto se te va la cabeza y qué temas vuelven.
- **Portátil y compartible.** Es un plugin: se instala en un comando y funciona igual
  en cualquier equipo.

---

## 🚀 Instalación

En Claude Code:

```
/plugin marketplace add wh0islins/cerebro-maestro-plugin
/plugin install cerebro-maestro
```

> ¿Prefieres clonarlo? `git clone https://github.com/wh0islins/cerebro-maestro-plugin.git`
> y luego `/plugin marketplace add /ruta/al/repo`.

---

## 🛠️ Uso en 3 pasos

1. **Monta el vault:**
   ```
   /cerebro-init
   ```
   (opcional: `/cerebro-init ~/Desktop/Mi-Cerebro` para elegir la ruta)

   Esto crea la estructura y deja la regla de trabajo en tu `~/.claude/CLAUDE.md`.

2. **Llénalo en Obsidian:** escribe tus reglas en `permanent/` y crea una carpeta por
   proyecto copiando `proyectos/_plantilla/`.

3. **Trabaja normal.** Desde ahí Claude consulta el vault (Pendientes primero) antes de
   ponerse a hacer cualquier cosa.

---

## 📦 Qué incluye

| Componente | Qué hace |
|---|---|
| **Comando `/cerebro-init`** | Crea el vault (`permanent/`, `proyectos/_plantilla/`) y la regla en `~/.claude/CLAUDE.md`. |
| **Comando `/docs-init`** | Arma o audita el kit de docs para agentes de un repo: `AGENTS.md`, `docs/ARCHITECTURE`, `SECURITY`, `TESTING`, `DESIGN_SYSTEM`, `PRD` y `.env.example`, según el tipo de proyecto. |
| **Comando `/enlazar`** | Conecta una nota con los proyectos, reglas y conceptos que ya existen: enlaza la primera mención, agrega `relacionado:` y lista la nota en su proyecto. Te muestra el cambio antes de escribir y verifica que no queden enlaces rotos. |
| **Comando `/cerebro-mapa`** | Genera una página local con todo el vault como nube de partículas (un punto por nota) que se reordena en Wheel, Clusters, Ribbon, Barras y Grid. Clic en un punto abre la nota en Obsidian. |
| **Skill `cerebro-maestro`** | Le enseña a Claude a usar el vault como fuente de verdad y a mantener memoria persistente sin inventar datos. |
| **Skills `obsidian-markdown`, `obsidian-bases`, `json-canvas`** | El formato de Obsidian bien escrito (wikilinks, propiedades, callouts, embeds, vistas `.base`, lienzos `.canvas`). Vienen de [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) con una capa de reglas del Cerebro Maestro encima. |

### Estructura que genera

```
Cerebro-Maestro/
├── README.md
├── permanent/                 # reglas globales (mandan sobre todo)
│   └── reglas-globales.md
└── proyectos/
    └── _plantilla/            # copia esto por cada proyecto nuevo
        └── _plantilla.md      # Pendientes primero → Contexto → Decisiones → Enlaces
```

---

## 📚 Kit de docs para agentes (`/docs-init`)

Cursor, Codex y Claude Code trabajan mejor cuando el repo les dice qué es, cómo se corre
y qué no se toca. `/docs-init` lee el repo y la nota del proyecto en tu vault, clasifica
el proyecto y te propone **solo los docs que le sirven**:

| Tipo de proyecto | Qué lleva |
|---|---|
| App en producción | base + ARCHITECTURE + SECURITY + TESTING (+ DESIGN_SYSTEM si tiene UI) |
| Herramienta interna con acceso a datos o shell | base + SECURITY |
| Proyecto nuevo | base + PRD + ARCHITECTURE |
| Web estática, experimento | README + AGENTS.md corto |
| Archivado | solo un aviso de ARCHIVADO |

**Base** = `README.md` + `AGENTS.md` + `CLAUDE.md` (que solo dice `@AGENTS.md`) + `.env.example`.

```
/docs-init             # propone y, con tu ok, genera
/docs-init audit       # solo lectura: qué falta, qué está desactualizado, llaves en el código
```

Reglas: nunca escribe valores de secretos, no pisa docs existentes (muestra el diff), no
toca el vault y no hace commits. Lo que no sabe lo deja como `TODO`.

---

## 🔗 Notas conectadas (`/enlazar`)

Una nota sin enlaces es una isla: no aparece en el grafo de nadie y nadie la encuentra.

```
/enlazar proyectos/ideas/2026-12-07-mi-idea.md       # propone, muestra y, con tu ok, escribe
/enlazar mi-idea ver                                  # solo mira qué enlazaría
```

Qué hace:
1. Lee la nota y el catálogo del vault (proyectos, `permanent/`, el resto).
2. Encuentra lo que la nota **menciona sin enlazar** y los conceptos que trata.
3. Enlaza la primera mención, agrega `relacionado: ["[[...]]"]` y deja una línea en la nota
   del proyecto para que la liste.
4. Verifica con `scripts/enlaces.py verificar` que todos los enlaces resuelven.

Solo enlaza a notas que **existen**: no crea notas fantasma en tu grafo. Para ver las notas
relacionadas de cualquier nota, copia `templates/obsidian/relacionado.base` a tu vault y
embébela con `![[relacionado.base]]`.

---

## 🌌 Mapa de partículas (`/cerebro-mapa`)

Cada nota del vault es un punto verde sobre negro. Un panel lateral cambia la forma y
los ejes, y los puntos viajan con una transición animada:

| Forma | Qué muestra |
|---|---|
| **Wheel** | Una cuña por semana o mes (también mes del año o día de la semana). Ves en qué semanas escribiste más. |
| **Clusters** | Un bloque por proyecto, fuente, tipo, año o tag, con su conteo. ¿De qué hablas más? |
| **Ribbon** | Una franja por proyecto con las notas en el tiempo. ¿Qué vuelve y cuándo? |
| **Barras** | Una barra por tipo, fuente, proyecto, año o tag. |
| **Grid** | Todas las notas en orden, por fecha o agrupadas. |

- **Resaltar:** busca por título o tag, o elige un proyecto, tag o tipo. El resto se apaga.
- **Fuentes:** prende o apaga carpetas (`chats`, `logs`, `proyectos`…).
- **Clic en un punto** abre la nota en Obsidian. Las teclas `1`–`5` cambian la forma.

```
/cerebro-mapa                 # usa el vault del Cerebro Maestro
/cerebro-mapa ~/Mi-Cerebro    # u otra ruta
```

Solo lee metadatos (título, carpeta, fecha, tipo, tags), nunca el cuerpo de las notas.
Escribe `particulas.html` y `particulas.json` en `<vault>/.cerebro-maestro/` (carpeta
oculta: Obsidian no la indexa) y la abre en el navegador. Es local, sin librerías ni
red: Node 18+ y un navegador. Para actualizarla, vuelve a correr el comando.

---

## ⚠️ Nota

Claude Code **no se dispara solo al abrir Obsidian**. El plugin actúa cuando abres una
sesión de Claude Code en ese equipo. Automatizar algo *al abrir Obsidian* requeriría un
plugin de Obsidian aparte; esto no lo cubre.

---

## 📄 Licencia

MIT — úsalo, modifícalo y compártelo libremente.

Los skills de Obsidian y la plantilla `relacionado.base` parten del trabajo de Steph Ango
([kepano](https://github.com/kepano)), también MIT: ver
[`THIRD_PARTY_NOTICES.md`](cerebro-maestro/THIRD_PARTY_NOTICES.md).
