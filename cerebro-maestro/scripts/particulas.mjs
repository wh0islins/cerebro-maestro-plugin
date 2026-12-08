#!/usr/bin/env node
// Recorre un vault Cerebro Maestro y lo pinta como nube de particulas.
// Uso: node particulas.mjs <ruta-del-vault> [--out <archivo.html>] [--no-open]
// Solo lee metadatos (titulo, carpeta, fecha, tipo, tags), nunca el contenido.
// Escribe <vault>/.cerebro-maestro/particulas.html (+ particulas.json) y lo abre.

import { readdirSync, readFileSync, statSync, mkdirSync, writeFileSync, existsSync } from "node:fs";
import { join, relative, basename, dirname, sep, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { homedir, platform } from "node:os";
import { spawn } from "node:child_process";

const args = process.argv.slice(2);
const flag = (name) => args.includes(name);
const opt = (name) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
const positional = args.filter((a, i) => !a.startsWith("--") && args[i - 1] !== "--out");

const expand = (p) => resolve(p.replace(/^~(?=$|\/)/, homedir()));
const vault = expand(positional[0] || process.env.CEREBRO_VAULT || "~/Desktop/Cerebro-Maestro");
if (!existsSync(vault) || !statSync(vault).isDirectory()) {
  console.error(`No encuentro el vault en ${vault}. Pasa la ruta: node particulas.mjs <ruta-del-vault>`);
  process.exit(1);
}

// Carpetas que no son notas: ocultas (.obsidian, .trash, .cerebro-maestro…) y plantillas.
const SKIP_DIRS = new Set(["node_modules", "templates", "_plantilla"]);
const files = [];
(function walk(dir) {
  for (const ent of readdirSync(dir, { withFileTypes: true })) {
    if (ent.name.startsWith(".")) continue;
    const full = join(dir, ent.name);
    if (ent.isDirectory()) { if (!SKIP_DIRS.has(ent.name)) walk(full); }
    else if (ent.isFile() && ent.name.endsWith(".md")) files.push(full);
  }
})(vault);

// Frontmatter YAML minimo: "clave: valor", listas "- x" y listas en linea "[a, b]".
function frontmatter(text) {
  if (!text.startsWith("---")) return {};
  const end = text.indexOf("\n---", 3);
  if (end < 0) return {};
  const fm = {};
  let key = null;
  for (const line of text.slice(3, end).split("\n")) {
    const kv = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (kv) {
      key = kv[1];
      const v = kv[2].trim();
      if (v.startsWith("[") && v.endsWith("]")) fm[key] = v.slice(1, -1).split(",").map(clean).filter(Boolean);
      else fm[key] = v === "" ? [] : clean(v);
      continue;
    }
    const item = line.match(/^\s+-\s+(.*)$/);
    if (item && key && Array.isArray(fm[key])) fm[key].push(clean(item[1]));
  }
  return fm;
}
function clean(v) { return String(v).trim().replace(/^["']|["']$/g, "").replace(/^\[\[([^\]|]+)(\|[^\]]*)?\]\]$/, "$1").trim(); }
const asText = (v) => (Array.isArray(v) ? v[0] || "" : v || "");
const isoDay = (v) => { const m = String(asText(v)).match(/\d{4}-\d{2}-\d{2}/); return m ? m[0] : ""; };

// Nombres de proyecto = subcarpetas de proyectos/. Sirven para ubicar chats y logs por tag.
const projDir = join(vault, "proyectos");
const projects = existsSync(projDir)
  ? new Set(readdirSync(projDir, { withFileTypes: true }).filter((e) => e.isDirectory() && !e.name.startsWith(".") && !e.name.startsWith("_")).map((e) => e.name))
  : new Set();

const KIND_BY_SOURCE = { chats: "chat", logs: "log", permanent: "permanent", references: "reference", proyectos: "proyecto", inbox: "inbox", fleeting: "fleeting" };

const notas = [];
for (const full of files) {
  let text = "";
  try { text = readFileSync(full, "utf8").slice(0, 8000); } catch { continue; }
  const fm = frontmatter(text);
  const rel = relative(vault, full).split(sep).join("/");
  const parts = rel.split("/");
  const name = basename(full, ".md");
  const source = parts.length > 1 ? parts[0] : "(raíz)";

  const tags = (Array.isArray(fm.tags) ? fm.tags : fm.tags ? String(fm.tags).split(/[ ,]+/) : [])
    .map((t) => t.replace(/^#/, "").trim().toLowerCase())
    .filter((t) => t && t !== "chat-import");

  let project = "";
  if (parts[0] === "proyectos" && parts.length >= 3) project = parts[1];
  else if (asText(fm.proyecto)) project = asText(fm.proyecto).toLowerCase();
  else project = tags.find((t) => projects.has(t)) || "";

  const kind = (asText(fm.tipo) || asText(fm.type) || KIND_BY_SOURCE[source] || "nota").split("|")[0].trim().toLowerCase();

  let date = isoDay(name.match(/^\d{4}-\d{2}-\d{2}/)?.[0]) || isoDay(fm.fecha) || isoDay(fm.created) || isoDay(fm.date);
  if (!date) { const st = statSync(full); date = new Date(st.birthtimeMs || st.mtimeMs).toISOString().slice(0, 10); }

  const title = asText(fm.title) || name.replace(/^\d{4}-\d{2}-\d{2}[\s_-]*/, "").replace(/\s*\([0-9a-f]{6,}\)$/, "") || name;

  notas.push({ titulo: title, ruta: rel.replace(/\.md$/, ""), fuente: source, proyecto: project, tipo: kind, fecha: date, tags });
}
notas.sort((a, b) => (a.fecha < b.fecha ? -1 : a.fecha > b.fecha ? 1 : 0));

const vaultName = basename(vault);
const outHtml = opt("--out") ? expand(opt("--out")) : join(vault, ".cerebro-maestro", "particulas.html");
mkdirSync(dirname(outHtml), { recursive: true });

const data = { vault: vaultName, generado: new Date().toISOString(), notas };
writeFileSync(outHtml.replace(/\.html$/, "") + ".json", JSON.stringify(data, null, 1));

// En la pagina va compacto (arrays) para que pese poco.
const compact = { vault: vaultName, generado: data.generado, notas: notas.map((n) => [n.titulo, n.ruta, n.fuente, n.proyecto, n.tipo, n.fecha, n.tags]) };
const here = dirname(fileURLToPath(import.meta.url));
const template = readFileSync(join(here, "..", "templates", "particulas", "index.html"), "utf8");
const html = template.replace("/*__DATA__*/null", () => JSON.stringify(compact).replace(/</g, "\\u003c"));
writeFileSync(outHtml, html);

// Resumen
const count = (key) => Object.entries(notas.reduce((m, n) => ((m[n[key] || "—"] = (m[n[key] || "—"] || 0) + 1), m), {})).sort((a, b) => b[1] - a[1]);
console.log(`${notas.length} notas · ${notas[0]?.fecha || "?"} → ${notas.at(-1)?.fecha || "?"}`);
console.log(`Fuentes: ${count("fuente").map(([k, v]) => `${k} ${v}`).join(" · ")}`);
console.log(`Proyectos top: ${count("proyecto").filter(([k]) => k !== "—").slice(0, 6).map(([k, v]) => `${k} ${v}`).join(" · ")}`);
console.log(`Página: ${outHtml}`);

if (!flag("--no-open")) {
  const os = platform();
  const [cmd, cmdArgs] = os === "darwin" ? ["open", [outHtml]] : os === "win32" ? ["cmd", ["/c", "start", "", outHtml]] : ["xdg-open", [outHtml]];
  try { spawn(cmd, cmdArgs, { stdio: "ignore", detached: true }).unref(); } catch {}
}
