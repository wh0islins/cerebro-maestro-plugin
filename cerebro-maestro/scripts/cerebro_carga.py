#!/usr/bin/env python3
"""cerebro_carga.py: escanea un vault Cerebro Maestro y genera la vista
"Second Brain" (un solo HTML local, sin servidor ni dependencias).

El codigo decide, el modelo no: todo sale de reglas deterministas, asi que la
corrida gasta 0 tokens. El HTML lleva rutas, titulos, conteos y links; nunca el
contenido de las notas.

Uso:
  python3 cerebro_carga.py [--vault RUTA] [--repo RUTA] [--proyecto NOMBRE]
                          [--limite 200] [--incluir-chats] [--out RUTA] [--json] [--no-open]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HOME = Path.home()
PLANTILLA = Path(__file__).resolve().parent.parent / "templates" / "carga" / "index.html"

# Carpetas que no se escanean nunca (ruido o datos generados).
SALTAR = {".obsidian", ".git", ".trash", ".cerebro-maestro", ".scripts", "node_modules", "graphify"}
GATE = 0.85          # similitud desde la que una regla se da por duplicada sin preguntar
GATE_HUMANO = 0.60   # entre esto y GATE va a revision humana

# Patrones de llaves: solo para TAPAR texto y contar notas con posibles claves.
LLAVES = [
    r"sk-ant-[A-Za-z0-9_\-]{10,}",
    r"sk-[A-Za-z0-9]{20,}",
    r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"xox[abposr]-[A-Za-z0-9\-]{10,}",
    r"AKIA[0-9A-Z]{16}",
    r"AIza[0-9A-Za-z_\-]{30,}",
    r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}",
    r"ntn_[A-Za-z0-9]{20,}",
    r"secret_[A-Za-z0-9]{20,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
]
RE_LLAVE = re.compile("|".join(LLAVES))
RE_ASIGNA = re.compile(
    r"(?i)\b(api[_-]?key|token|secret|password|contrase(?:n|ñ)a|service_role)\b\s*[:=]\s*['\"]?([^\s'\"`]{12,})"
)

RE_LINK = re.compile(r"(!?)\[\[([^\]\|#\^]+)(?:[#\^][^\]\|]*)?(?:\|[^\]]*)?\]\]")
RE_FENCE = re.compile(r"```.*?```", re.S)
RE_INLINE = re.compile(r"`[^`\n]*`")
RE_BACKTICK = re.compile(r"`([^`\n]+)`")
RE_IMPORT = re.compile(r"^@(\S+)", re.M)
RE_H = re.compile(r"^(#{1,3})\s+(.+?)\s*$", re.M)
FM_CLAVES = ("tipo", "type", "estado", "status", "proyecto", "project", "fecha", "date", "tags")


# ───────────────────────── utilidades ─────────────────────────

def tapar(texto: str) -> str:
    texto = RE_LLAVE.sub("••••", texto)
    return RE_ASIGNA.sub(lambda m: f"{m.group(1)}=••••", texto)


def tiene_llave(texto: str) -> bool:
    return bool(RE_LLAVE.search(texto) or RE_ASIGNA.search(texto))


def leer(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def tokens(texto: str) -> int:
    # Aproximacion estandar: ~4 caracteres por token.
    return max(1, round(len(texto) / 4)) if texto else 0


def lineas(texto: str) -> int:
    return texto.count("\n") + (1 if texto and not texto.endswith("\n") else 0)


def normal(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"\[\[([^\]\|]+)(\|[^\]]*)?\]\]", r"\1", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def frontmatter(texto: str) -> tuple[dict, str]:
    if not texto.startswith("---"):
        return {}, texto
    fin = texto.find("\n---", 3)
    if fin == -1:
        return {}, texto
    bloque, cuerpo = texto[3:fin], texto[fin + 4:]
    fm = {}
    for ln in bloque.splitlines():
        m = re.match(r"^([A-Za-z_\-]+):\s*(.*)$", ln)
        if m and m.group(1).lower() in FM_CLAVES and m.group(2).strip():
            fm[m.group(1).lower()] = tapar(m.group(2).strip().strip("\"'"))[:80]
    return fm, cuerpo


def titulo(cuerpo: str, defecto: str) -> str:
    m = RE_H.search(cuerpo)
    return tapar(m.group(2))[:120] if m else defecto


def secciones(texto: str) -> list[dict]:
    """## encabezados de un CLAUDE.md con cuantas lineas pesa cada seccion."""
    filas = texto.splitlines()
    marcas = [(i, m.group(2)) for i, ln in enumerate(filas) if (m := re.match(r"^(#{1,3})\s+(.+)$", ln))]
    out = []
    for k, (i, nombre) in enumerate(marcas):
        fin = marcas[k + 1][0] if k + 1 < len(marcas) else len(filas)
        out.append({"nombre": tapar(nombre)[:80], "lineas": fin - i})
    return out


# ───────────────────────── deteccion ─────────────────────────

def es_vault(p: Path) -> bool:
    return p.is_dir() and (p / "proyectos").is_dir() and (p / "permanent").is_dir()


def detectar_vault(arg: str | None) -> Path | None:
    for c in (arg, os.environ.get("CEREBRO_VAULT")):
        if c:
            p = Path(c).expanduser()
            return p if es_vault(p) else None
    glob = HOME / ".claude" / "CLAUDE.md"
    for ruta in re.findall(r"`(~?/[^`]+)`", leer(glob)):
        p = Path(ruta.rstrip("/")).expanduser()
        if es_vault(p):
            return p
    for p in (HOME / "Desktop" / "Cerebro-Maestro", HOME / "Cerebro-Maestro"):
        if es_vault(p):
            return p
    return None


# ───────────────────────── escaneo ─────────────────────────

def escanear(vault: Path, incluir_chats: bool):
    saltar = set(SALTAR) | (set() if incluir_chats else {"chats"})
    notas, adjuntos = [], set()
    for raiz, dirs, archivos in os.walk(vault):
        fuera = Path(raiz) != vault and any(
            parte in saltar for parte in Path(raiz).relative_to(vault).parts)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SALTAR)
        for a in sorted(archivos):
            p = Path(raiz) / a
            rel = p.relative_to(vault).as_posix()
            if a.lower().endswith(".md") and not fuera:
                notas.append((rel, p))
            else:
                # adjuntos y notas que no se dibujan (p. ej. chats/): existen,
                # asi que un link a ellas no cuenta como roto.
                adjuntos.add(a.lower())
                adjuntos.add(rel.lower())
                if a.lower().endswith(".md"):
                    adjuntos.add(a.lower()[:-3])
                    adjuntos.add(rel.lower()[:-3])
    return notas, adjuntos


def construir(vault: Path, incluir_chats: bool):
    t0 = time.perf_counter()
    archivos, adjuntos = escanear(vault, incluir_chats)

    nodos, por_nombre, por_ruta, textos = [], defaultdict(list), {}, {}
    for i, (rel, p) in enumerate(archivos):
        texto = leer(p)
        fm, cuerpo = frontmatter(texto)
        partes = rel.split("/")
        nombre = Path(rel).stem
        nodos.append({
            "id": i,
            "ruta": rel,
            "nombre": tapar(nombre),
            "carpeta": partes[0] if len(partes) > 1 else "/",
            "sub": partes[1] if len(partes) > 2 else "",
            "titulo": titulo(cuerpo, tapar(nombre)),
            "lineas": lineas(texto),
            "tokens": tokens(texto),
            "fm": fm,
            "llave": tiene_llave(texto),
            "entra": 0,
            "sale": 0,
        })
        textos[i] = texto
        por_nombre[nombre.lower()].append(i)
        por_ruta[rel.lower()[:-3]] = i

    def resolver(destino: str) -> int | None:
        d = destino.strip().lower()
        if d.endswith(".md"):
            d = d[:-3]
        if d in por_ruta:
            return por_ruta[d]
        cands = por_nombre.get(d.rsplit("/", 1)[-1])
        if not cands:
            return None
        if "/" in d:
            for c in cands:
                if nodos[c]["ruta"].lower()[:-3].endswith(d):
                    return c
        return min(cands, key=lambda c: nodos[c]["ruta"].count("/"))

    aristas, rotos, vistas = [], [], set()
    for n in nodos:
        texto = RE_INLINE.sub("", RE_FENCE.sub("", textos[n["id"]]))
        for emb, destino in RE_LINK.findall(texto):
            dest = destino.strip()
            j = resolver(dest)
            if j is None:
                d = dest.lower().removesuffix(".md")
                if d in adjuntos or d.rsplit("/", 1)[-1] in adjuntos:
                    continue
                rotos.append({"desde": n["ruta"], "a": tapar(dest)[:80]})
                continue
            if j == n["id"] or (n["id"], j) in vistas:
                continue
            vistas.add((n["id"], j))
            aristas.append([n["id"], j, "link"])

    # Referencias desde CLAUDE.md / AGENTS.md: rutas en `backticks` que apuntan a notas.
    for n in nodos:
        if Path(n["ruta"]).name not in ("CLAUDE.md", "AGENTS.md"):
            continue
        for ref in RE_BACKTICK.findall(textos[n["id"]]):
            ref = ref.strip().rstrip("/")
            if not ref or " " in ref or ref.startswith("/"):
                continue
            j = resolver(ref) if ref.endswith(".md") or "/" in ref else None
            if j is not None and j != n["id"] and (n["id"], j) not in vistas:
                vistas.add((n["id"], j))
                aristas.append([n["id"], j, "ref"])

    for a, b, _ in aristas:
        nodos[a]["sale"] += 1
        nodos[b]["entra"] += 1

    ms = round((time.perf_counter() - t0) * 1000)
    return nodos, aristas, rotos, textos, ms


# ───────────────────────── cola de carga ─────────────────────────

def item(nombre, ruta_mostrar, texto, modo, por_que, nodo=None, limite=None):
    return {
        "nombre": nombre,
        "ruta": ruta_mostrar,
        "lineas": lineas(texto),
        "tokens": tokens(texto),
        "modo": modo,          # siempre | regla | demanda
        "por_que": por_que,
        "nodo": nodo,
        "limite": limite,
    }


def corto(p: Path) -> str:
    try:
        return "~/" + p.relative_to(HOME).as_posix()
    except ValueError:
        return p.as_posix()


def cola_de_carga(vault: Path, repo: Path, proyecto: str | None, nodos, limite: int):
    cola, idx = [], {n["ruta"]: n["id"] for n in nodos}

    def imports(texto: str, base: Path, origen: str):
        for ref in RE_IMPORT.findall(texto):
            p = (base / ref).expanduser() if not ref.startswith(("~", "/")) else Path(ref).expanduser()
            if p.is_file():
                t = leer(p)
                cola.append(item(p.name, corto(p), t, "siempre", f"importado con @ desde {origen}"))

    glob = HOME / ".claude" / "CLAUDE.md"
    if glob.is_file():
        t = leer(glob)
        cola.append(item("CLAUDE.md (global)", corto(glob), t, "siempre", "Claude Code lo carga en toda sesión", limite=limite))
        imports(t, glob.parent, "el CLAUDE.md global")

    vistos = set()
    for carpeta in [repo, *repo.parents]:
        for nombre in ("CLAUDE.md", "CLAUDE.local.md"):
            p = carpeta / nombre
            if p.is_file() and p != glob and p not in vistos:
                vistos.add(p)
                t = leer(p)
                cola.append(item(f"{nombre} ({carpeta.name or '/'})", corto(p), t, "siempre",
                                 "CLAUDE.md del repo o de una carpeta padre", limite=limite))
                imports(t, carpeta, nombre)
        if carpeta == HOME:
            break

    clave = re.sub(r"[^A-Za-z0-9]", "-", str(repo.resolve()))
    mem = HOME / ".claude" / "projects" / clave / "memory" / "MEMORY.md"
    if mem.is_file():
        t = leer(mem)
        cola.append(item("MEMORY.md", corto(mem), t, "siempre",
                         "auto-memoria del repo (Claude Code lee las primeras 200 líneas)", limite=200))

    v_claude = vault / "CLAUDE.md"
    if v_claude.is_file():
        cola.append(item("CLAUDE.md (vault)", corto(v_claude), leer(v_claude), "regla",
                         "lo pide la regla de Cerebro Maestro", nodo=idx.get("CLAUDE.md"), limite=limite))

    if proyecto:
        dirp = vault / "proyectos" / proyecto
        nota = dirp / f"{proyecto}.md"
        if not nota.is_file() and dirp.is_dir():
            mds = sorted(dirp.glob("*.md"))
            nota = mds[0] if mds else nota
        if nota.is_file():
            rel = nota.relative_to(vault).as_posix()
            cola.append(item(nota.name, rel, leer(nota), "regla",
                             "nota del proyecto (Pendientes primero)", nodo=idx.get(rel), limite=limite))

    for n in sorted((n for n in nodos if n["carpeta"] == "permanent" and "/" not in n["ruta"][10:]),
                    key=lambda n: n["ruta"]):
        cola.append({"nombre": n["nombre"] + ".md", "ruta": n["ruta"], "lineas": n["lineas"],
                     "tokens": n["tokens"], "modo": "demanda",
                     "por_que": "regla global en permanent/: se consulta cuando aplica",
                     "nodo": n["id"], "limite": None})

    # Skills: al iniciar solo se carga su descripcion; el cuerpo es a demanda.
    for base in (HOME / ".claude" / "skills", repo / ".claude" / "skills"):
        if not base.is_dir():
            continue
        for sk in sorted(base.glob("*/SKILL.md")):
            t = leer(sk)
            m = re.search(r"^description:\s*(.+)$", t, re.M)
            desc = m.group(1) if m else ""
            cola.append({"nombre": f"skill: {sk.parent.name}", "ruta": corto(sk), "lineas": lineas(t),
                         "tokens": tokens(t), "tokens_inicio": tokens(desc) + 8, "modo": "demanda",
                         "por_que": "solo la descripción entra al iniciar", "nodo": None, "limite": None})
    return cola


# ───────────────────────── auditoria ─────────────────────────

def frases_regla(texto: str) -> list[str]:
    _, cuerpo = frontmatter(texto)
    cuerpo = RE_FENCE.sub("", cuerpo)
    out = []
    for ln in cuerpo.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith(("#", "|", ">", "---", "![[")):
            continue
        ln = re.sub(r"^([-*+]|\d+[.)])\s+(\[[ xX]\]\s+)?", "", ln)
        if len(normal(ln).split()) >= 6:
            out.append(ln)
    return out


def duplicados(fuentes: list[tuple[str, str]]):
    """Compara frases entre archivos distintos. Devuelve decisiones tipadas con su
    confianza: >= GATE se da por duplicada (codigo actua), entre GATE_HUMANO y GATE
    va a revision humana."""
    frases = []
    for ruta, texto in fuentes:
        for f in frases_regla(texto):
            pal = normal(f).split()
            frases.append((ruta, f, set(pal), len(pal)))
    # Indice invertido por palabra rara para no comparar todo contra todo.
    df = Counter(w for _, _, s, _ in frases for w in s)
    idx = defaultdict(list)
    for k, (_, _, s, _) in enumerate(frases):
        for w in sorted(s, key=lambda w: df[w])[:3]:
            idx[w].append(k)
    pares, vistos = [], set()
    for lista in idx.values():
        if len(lista) > 400:
            continue
        for a, b in itertools.combinations(lista, 2):
            if (a, b) in vistos:
                continue
            vistos.add((a, b))
            ra, fa, sa, la = frases[a]
            rb, fb, sb, lb = frases[b]
            if ra == rb or min(la, lb) / max(la, lb) < 0.5:
                continue
            j = len(sa & sb) / len(sa | sb)
            if j >= GATE_HUMANO:
                pares.append({
                    "a": ra, "b": rb, "frase_a": tapar(fa)[:160], "frase_b": tapar(fb)[:160],
                    "conf": round(j, 2), "destino": "code" if j >= GATE else "human",
                })
    pares.sort(key=lambda p: -p["conf"])
    return pares


def archivos_iguales(fuentes):
    out = []
    for (ra, ta), (rb, tb) in itertools.combinations(fuentes, 2):
        if ta.strip() and normal(ta) == normal(tb):
            out.append({"a": ra, "b": rb, "lineas": lineas(ta)})
    return out


def auditar(vault, nodos, aristas, rotos, textos, cola, limite):
    chequeos = []

    def chk(tipo, pregunta, respuesta, conf, detalle, items=None, nivel="ok"):
        chequeos.append({"tipo": tipo, "pregunta": pregunta, "respuesta": respuesta,
                         "conf": conf, "destino": "code" if conf >= GATE else "human",
                         "detalle": detalle, "items": items or [], "nivel": nivel})

    # 1. CLAUDE.md / MEMORY.md por encima del limite
    largos = [c for c in cola if c.get("limite") and c["lineas"] > c["limite"]]
    extra = [n for n in nodos if Path(n["ruta"]).name in ("CLAUDE.md", "AGENTS.md")
             and n["ruta"] != "CLAUDE.md" and n["lineas"] > limite]
    items = [f'{c["ruta"]} · {c["lineas"]}/{c["limite"]} líneas' for c in largos] + \
            [f'{n["ruta"]} · {n["lineas"]}/{limite} líneas' for n in extra]
    chk("Bool", "claude_md_dentro_del_limite", "no" if items else "sí", 1.0,
        f"Límite {limite} líneas para CLAUDE.md y la nota del proyecto (MEMORY.md: 200, lo que pasa de ahí no se carga).",
        items, "alto" if items else "ok")

    # 2. Carga fija por sesion
    fijo = sum(c["tokens"] for c in cola if c["modo"] == "siempre")
    regla = sum(c["tokens"] for c in cola if c["modo"] == "regla")
    skills = sum(c.get("tokens_inicio", 0) for c in cola if c["modo"] == "demanda")
    perm = sum(c["tokens"] for c in cola if c["ruta"].startswith("permanent/"))
    total = fijo + regla + skills
    nivel = "alto" if total > 40000 else "medio" if total > 20000 else "ok"
    chk("Score", "carga_por_sesion", f"{total:,} tok".replace(",", "."), 1.0,
        f"siempre {fijo:,} · por regla {regla:,} · descripciones de skills {skills:,}"
        f" · permanent/ entero (si se leyera todo): {perm:,}".replace(",", "."),
        [], nivel)

    # 3. Huerfanas
    huerf = [n for n in nodos if n["entra"] == 0 and n["sale"] == 0]
    por_carp = Counter(n["carpeta"] for n in huerf)
    chk("Score", "notas_huerfanas", str(len(huerf)), 1.0,
        "Sin links que entren ni salgan: " + ", ".join(f"{c} {k}" for c, k in por_carp.most_common(6)),
        [n["ruta"] for n in sorted(huerf, key=lambda n: n["ruta"])],
        "medio" if len(huerf) > len(nodos) * 0.2 else "ok")

    # 4. Links rotos
    chk("Score", "links_rotos", str(len(rotos)), 1.0,
        "[[links]] que no llevan a ninguna nota ni adjunto.",
        [f'{r["desde"]} → [[{r["a"]}]]' for r in rotos], "medio" if rotos else "ok")

    # 5. Reglas duplicadas (permanent/ + CLAUDE.md / AGENTS.md del vault + global)
    fuentes = [(n["ruta"], textos[n["id"]]) for n in nodos
               if n["carpeta"] == "permanent" or Path(n["ruta"]).name in ("CLAUDE.md", "AGENTS.md")]
    glob = HOME / ".claude" / "CLAUDE.md"
    if glob.is_file():
        fuentes.append(("~/.claude/CLAUDE.md", leer(glob)))
    iguales = archivos_iguales(fuentes)
    pares = duplicados(fuentes)
    auto = [p for p in pares if p["destino"] == "code"]
    humano = [p for p in pares if p["destino"] == "human"]
    items = [f'{i["a"]} = {i["b"]} (archivo idéntico, {i["lineas"]} líneas)' for i in iguales]
    total_frases = Counter(r for r, t in fuentes for _ in frases_regla(t))
    por_par = defaultdict(list)
    for p in auto:
        por_par[tuple(sorted((p["a"], p["b"])))].append(p)
    for (ra, rb), lista in sorted(por_par.items(), key=lambda kv: -len(kv[1])):
        menor = min(total_frases[ra], total_frases[rb]) or 1
        if len(lista) >= 10 and len(lista) / menor >= 0.6:
            items.append(f"{ra} ≈ {rb} · espejo: {len(lista)} de {menor} frases iguales")
        else:
            items += [f'{p["conf"]:.2f} · {p["a"]} ↔ {p["b"]} · «{p["frase_a"]}»' for p in lista]
    chk("Bool", "reglas_duplicadas", "sí" if items else "no", 1.0,
        f"{len(iguales)} archivos idénticos · {len(auto)} frases ≥ {GATE} · {len(humano)} a revisión humana",
        items, "medio" if items else "ok")

    # 6. Posibles llaves en notas (solo ruta, nunca el valor)
    llaves = [n["ruta"] for n in nodos if n["llave"]]
    chk("Bool", "notas_con_posibles_claves", "sí" if llaves else "no", 1.0,
        "Patrones de llave o token. La página nunca muestra el valor.", llaves, "alto" if llaves else "ok")

    return chequeos, pares


# ───────────────────────── main ─────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault")
    ap.add_argument("--repo", default=os.getcwd(), help="repo desde el que se abre la sesión (por defecto: cwd)")
    ap.add_argument("--proyecto", help="nombre de la carpeta en proyectos/ (por defecto: se infiere del repo)")
    ap.add_argument("--limite", type=int, default=200, help="líneas máximas de un CLAUDE.md")
    ap.add_argument("--incluir-chats", action="store_true")
    ap.add_argument("--out", help="HTML de salida (por defecto: <vault>/.cerebro-maestro/carga.html)")
    ap.add_argument("--json", action="store_true", help="imprime el resumen en JSON en vez de texto")
    ap.add_argument("--no-open", action="store_true", help="no abre la página al terminar")
    a = ap.parse_args()

    vault = detectar_vault(a.vault)
    if not vault:
        sys.exit("No encontré el vault (necesita permanent/ y proyectos/). Pásalo con --vault RUTA.")
    repo = Path(a.repo).expanduser().resolve()

    proyecto = a.proyecto
    if not proyecto:
        nombres = {p.name.lower(): p.name for p in (vault / "proyectos").iterdir() if p.is_dir()}
        for parte in [repo.name, *[p.name for p in repo.parents][:2]]:
            if parte.lower() in nombres:
                proyecto = nombres[parte.lower()]
                break

    nodos, aristas, rotos, textos, ms = construir(vault, a.incluir_chats)
    cola = cola_de_carga(vault, repo, proyecto, nodos, a.limite)
    chequeos, pares = auditar(vault, nodos, aristas, rotos, textos, cola, a.limite)

    principal = next((c for c in cola if c["nombre"] == "CLAUDE.md (vault)"), None) or (cola[0] if cola else None)
    if principal and principal.get("nodo") is not None:
        mapa_texto = textos[principal["nodo"]]
    elif principal:
        mapa_texto = leer(Path(principal["ruta"].replace("~", str(HOME), 1)))
    else:
        mapa_texto = ""

    datos = {
        "generado": time.strftime("%Y-%m-%d %H:%M"),
        "vault": vault.name,
        "repo": repo.name,
        "proyecto": proyecto,
        "limite": a.limite,
        "gate": GATE,
        "escaneo_ms": ms,
        "chats_incluidos": a.incluir_chats,
        "nodos": nodos,
        "aristas": aristas,
        "cola": cola,
        "mapa": {"nombre": principal["nombre"] if principal else "", "ruta": principal["ruta"] if principal else "",
                 "lineas": lineas(mapa_texto), "secciones": secciones(mapa_texto)},
        "auditoria": chequeos,
        "revision_humana": [p for p in pares if p["destino"] == "human"][:60],
    }

    out = Path(a.out).expanduser() if a.out else vault / ".cerebro-maestro" / "carga.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    html = leer(PLANTILLA)
    if "/*__DATOS__*/" not in html:
        sys.exit(f"Plantilla no encontrada o sin marcador: {PLANTILLA}")
    js = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    out.write_text(html.replace("/*__DATOS__*/null", js), encoding="utf-8")

    resumen = {
        "html": str(out),
        "notas": len(nodos),
        "aristas": len(aristas),
        "escaneo_ms": ms,
        "proyecto": proyecto,
        "cola": [{k: c[k] for k in ("nombre", "lineas", "tokens", "modo")} for c in cola if c["modo"] != "demanda"],
        "skills": sum(1 for c in cola if c["modo"] == "demanda"),
        "auditoria": [{k: c[k] for k in ("pregunta", "respuesta", "detalle", "nivel")} | {"n": len(c["items"])}
                      for c in chequeos],
    }
    if a.json:
        print(json.dumps(resumen, ensure_ascii=False, indent=2))
    else:
        print(f"Página: {out}")
        print(f"{len(nodos)} notas · {len(aristas)} links · escaneo {ms} ms · tokens out 0")
        print(f"Proyecto: {proyecto or '(no hay nota para este repo)'}")
        for c in chequeos:
            print(f"  [{c['nivel']:>5}] {c['tipo']} {c['pregunta']} = {c['respuesta']} · {c['detalle']}"
                  + (f" ({len(c['items'])})" if c["items"] else ""))


    if not a.no_open:
        abrir = "open" if sys.platform == "darwin" else "xdg-open"
        try:
            import subprocess
            subprocess.Popen([abrir, str(out)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass


if __name__ == "__main__":
    main()
