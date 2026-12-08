#!/usr/bin/env python3
"""Ayudante de /enlazar para un vault de Obsidian (solo lectura, sin dependencias).

  enlaces.py catalogo  <vault>              notas que se pueden enlazar (TSV: tipo, nombre, ruta, alias)
  enlaces.py menciones <vault> <nota>       notas existentes que la nota menciona sin enlazar
  enlaces.py verificar <vault> <nota>...    enlaces rotos y wikilinks sin comillas en propiedades

Obsidian resuelve [[X]] por nombre de archivo (sin importar mayúsculas) o por ruta
relativa; eso es lo que se replica aquí. No escribe nada.
"""
import os
import re
import sys

OCULTAS = {".obsidian", ".trash", ".git", "node_modules"}
WIKI = re.compile(r"(!?)\[\[([^\]\n]+?)\]\]")
MIN_LARGO = 4  # nombres más cortos dan demasiados falsos positivos
# archivos de instrucciones para agentes: su nombre es una palabra común, no un concepto
IGNORAR = {"claude", "agents", "readme", "gemini", "index"}


def archivos(vault):
    for raiz, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in OCULTAS and not d.startswith(".")]
        for f in files:
            if not f.startswith("."):
                yield os.path.relpath(os.path.join(raiz, f), vault)


def partir(texto):
    """(frontmatter, cuerpo). frontmatter = '' si no hay."""
    if texto.startswith("---\n"):
        fin = texto.find("\n---", 4)
        if fin != -1:
            return texto[4:fin], texto[fin + 4:]
    return "", texto


def alias_de(front):
    m = re.search(r"^aliases:\s*(.*)$", front, re.M)
    if not m:
        return []
    linea = m.group(1).strip()
    if linea.startswith("["):
        return [a.strip().strip("\"'") for a in linea.strip("[]").split(",") if a.strip()]
    out = []
    for l in front[m.end():].splitlines():
        if not l.startswith((" ", "\t", "-")):
            break
        l = l.strip().lstrip("-").strip().strip("\"'")
        if l:
            out.append(l)
    return out


def tipo_de(ruta):
    partes = ruta.split(os.sep)
    nombre = os.path.splitext(partes[-1])[0]
    if len(partes) == 3 and partes[0] == "proyectos" and partes[1] == nombre:
        return "proyecto"
    if partes[0] == "permanent":
        return "permanent"
    return "nota"


def catalogo(vault):
    notas = []
    for ruta in archivos(vault):
        if not ruta.endswith(".md"):
            continue
        try:
            front, _ = partir(open(os.path.join(vault, ruta), encoding="utf-8").read(4000))
        except (OSError, UnicodeDecodeError):
            front = ""
        notas.append({
            "tipo": tipo_de(ruta),
            "nombre": os.path.splitext(os.path.basename(ruta))[0],
            "ruta": ruta,
            "alias": alias_de(front),
        })
    orden = {"proyecto": 0, "permanent": 1, "nota": 2}
    return sorted(notas, key=lambda n: (orden[n["tipo"]], n["ruta"]))


def indice(vault):
    """nombre-en-minúsculas -> rutas, y ruta-sin-extensión -> ruta, para resolver enlaces."""
    por_nombre, por_ruta = {}, {}
    for ruta in archivos(vault):
        base = os.path.basename(ruta)
        sin_ext = os.path.splitext(base)[0] if base.endswith(".md") else base
        por_nombre.setdefault(sin_ext.lower(), []).append(ruta)
        por_nombre.setdefault(base.lower(), []).append(ruta)
        r = ruta[:-3] if ruta.endswith(".md") else ruta
        por_ruta[r.lower().replace(os.sep, "/")] = ruta
    return por_nombre, por_ruta


def resuelve(destino, nota_ruta, por_nombre, por_ruta):
    destino = destino.split("|")[0].split("#")[0].strip()
    if not destino:  # [[#Encabezado]] de la misma nota
        return True
    d = destino.lower()
    if d.endswith(".md"):
        d = d[:-3]
    if "/" not in d:
        return d in por_nombre
    if d in por_ruta:
        return True
    carpeta = os.path.dirname(nota_ruta).lower().replace(os.sep, "/")
    rel = os.path.normpath(os.path.join(carpeta, d)).replace(os.sep, "/")
    if rel in por_ruta:
        return True
    return any(k.endswith("/" + d) for k in por_ruta)  # Obsidian acepta ruta parcial


def sin_codigo(texto):
    """Quita bloques de código y código en línea: Obsidian no lee enlaces ahí."""
    texto = re.sub(r"^(```|~~~).*?^\1", " ", texto, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", " ", texto)


def limpiar_cuerpo(cuerpo):
    """Quita bloques de código, código en línea, enlaces y URLs para buscar menciones sueltas."""
    cuerpo = sin_codigo(cuerpo)
    cuerpo = WIKI.sub(" ", cuerpo)
    cuerpo = re.sub(r"\[[^\]]*\]\([^)]*\)", " ", cuerpo)
    cuerpo = re.sub(r"https?://\S+", " ", cuerpo)
    return cuerpo


def menciones(vault, nota):
    ruta_nota = os.path.relpath(os.path.abspath(nota), vault)
    texto = open(nota, encoding="utf-8").read()
    front, cuerpo = partir(texto)
    ya = {m.group(2).split("|")[0].split("#")[0].strip().lower() for m in WIKI.finditer(sin_codigo(texto))}
    limpio = limpiar_cuerpo(cuerpo)
    props = front  # las propiedades de texto plano (proyecto: x) también cuentan
    out = []
    for n in catalogo(vault):
        if n["ruta"] == ruta_nota or n["nombre"].lower() in ya or n["nombre"].lower() in IGNORAR:
            continue
        for termino in [n["nombre"]] + n["alias"]:
            if len(termino) < MIN_LARGO:
                continue
            pat = re.compile(r"(?<![\w/-])" + re.escape(termino) + r"(?![\w/-])", re.I)
            en_cuerpo = pat.findall(limpio)
            en_props = pat.findall(props)
            if en_cuerpo or en_props:
                linea = next((l.strip() for l in limpio.splitlines() if pat.search(l)), "(en propiedades)")
                out.append((n["tipo"], n["nombre"], n["ruta"], termino, len(en_cuerpo) + len(en_props), linea[:140]))
                break
    return out


def verificar(vault, nota, por_nombre, por_ruta):
    problemas = []
    ruta_nota = os.path.relpath(os.path.abspath(nota), vault)
    texto = open(nota, encoding="utf-8").read()
    if texto.startswith("---\n") and texto.find("\n---", 4) == -1:
        problemas.append("frontmatter sin cerrar (falta la línea ---)")
    front, _ = partir(texto)
    for i, l in enumerate(front.splitlines(), 2):
        # un [[x]] sin comillas en YAML se lee como lista anidada, no como enlace
        if re.search(r"(:\s*|-\s+|\[\s*|,\s*)\[\[", l):
            problemas.append(f"línea {i}: wikilink sin comillas en propiedades → {l.strip()}")
    enlaces = 0
    for m in WIKI.finditer(sin_codigo(texto)):
        enlaces += 1
        if not resuelve(m.group(2), ruta_nota, por_nombre, por_ruta):
            problemas.append(f"enlace roto: {m.group(0)}")
    return enlaces, problemas


def main(argv):
    if len(argv) < 3 or argv[1] not in {"catalogo", "menciones", "verificar"}:
        print(__doc__.strip())
        return 2
    vault = os.path.abspath(os.path.expanduser(argv[2]))
    if argv[1] == "catalogo":
        for n in catalogo(vault):
            print("\t".join([n["tipo"], n["nombre"], n["ruta"], ", ".join(n["alias"])]))
        return 0
    if argv[1] == "menciones":
        for fila in menciones(vault, argv[3]):
            print("\t".join(str(c) for c in fila))
        return 0
    por_nombre, por_ruta = indice(vault)
    malos = 0
    for nota in argv[3:]:
        enlaces, problemas = verificar(vault, nota, por_nombre, por_ruta)
        estado = "OK" if not problemas else f"{len(problemas)} problema(s)"
        print(f"{os.path.relpath(nota, vault)}: {enlaces} enlaces, {estado}")
        for p in problemas:
            print(f"  - {p}")
        malos += bool(problemas)
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
