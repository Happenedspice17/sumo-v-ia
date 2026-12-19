#!/usr/bin/env python3
"""Rutas de Claude: mapa del repo y búsquedas cortas para no leer archivos completos.

Uso: python3 tools/mapa.py                 regenera MAPA.md (una línea por carpeta)
     python3 tools/mapa.py <carpeta>       archivos de la carpeta con su descripción
     python3 tools/mapa.py <archivo>       índice del archivo: funciones o títulos con líneas
     python3 tools/mapa.py def <nombre>    dónde se define (archivo:inicio-fin)
     python3 tools/mapa.py usa <texto>     qué archivos lo mencionan y en qué líneas
     python3 tools/mapa.py costo           cuánto contexto fijo carga Claude en este repo
Con las líneas, lee solo ese rango (Read con offset/limit). Solo biblioteca estándar.
"""
import ast
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUERA = {".git", "__pycache__", "node_modules", ".obsidian", "crudo", "respaldos", ".venv", "graphify-out"}
TEXTO = {".py", ".md", ".tsv", ".csv", ".json", ".js", ".ts", ".html", ".css", ".txt", ".yml", ".yaml",
         ".toml", ".c", ".h", ".cpp", ".ino", ".sh"}
MAX = 25
TOPE = 40          # líneas máximas que imprime una búsqueda
GRANDE = 1_000_000  # bytes: archivos más grandes no se buscan


def ignorar(p):
    return any(parte in FUERA or parte.startswith(".") and parte != ".claude" for parte in p.relative_to(RAIZ).parts)


def rel(p):
    return p.relative_to(RAIZ).as_posix()


def tok(n):
    return f"~{n / 3.5 / 1000:.1f}k tok" if n >= 3500 else f"~{n / 3.5:.0f} tok"


def primera_linea(readme):
    texto = readme.read_text(encoding="utf-8", errors="ignore").splitlines()
    for linea in texto[:15]:
        if linea.startswith("description:"):
            return linea.split(":", 1)[1].strip()[:140]
    for linea in texto:
        t = linea.strip().lstrip("#").strip().removeprefix("- ")
        if t in ("---",) or ":" in t[:20] and t.split(":")[0].isidentifier():
            continue
        if t and not t.startswith(("<", "!", "[", "|", "```")) and t.lower() != readme.parent.name.lower() + "/":
            return t[:140]
    return ""


def doc1(nodo):
    d = ast.get_docstring(nodo)
    return d.strip().splitlines()[0][:90] if d and d.strip() else ""


def describe(p):
    if p.suffix == ".py":
        try:
            return doc1(ast.parse(p.read_text(encoding="utf-8")))
        except (SyntaxError, UnicodeDecodeError, ValueError):
            return ""
    if p.suffix == ".tsv":
        with open(p, encoding="utf-8", errors="ignore") as f:
            cab = f.readline().strip().replace("\t", ", ")
            n = sum(1 for _ in f)
        return f"{n} filas · {cab[:100]}"
    if p.suffix == ".md":
        return primera_linea(p)
    return ""


def archivos_de(d):
    return sorted(f for f in d.iterdir() if f.is_file() and not ignorar(f) and f.name != "MAPA.md")


def codigo():
    return (f for f in sorted(RAIZ.rglob("*.py")) if not ignorar(f))


def textos():
    return (f for f in sorted(RAIZ.rglob("*")) if f.is_file() and f.suffix in TEXTO and not ignorar(f)
            and f.name != "MAPA.md" and f.stat().st_size < GRANDE)


def detalle(d):
    arch = archivos_de(d)
    for f in arch[:MAX * 4]:
        desc = describe(f)
        print(rel(f) + (f" — {desc}" if desc else ""))
    if len(arch) > MAX * 4:
        print(f"… {len(arch) - MAX * 4} archivos más")


def firma(n):
    if isinstance(n, ast.ClassDef):
        return f"class {n.name}"
    args = [a.arg for a in n.args.args]
    if n.args.vararg:
        args.append("*" + n.args.vararg.arg)
    if n.args.kwarg:
        args.append("**" + n.args.kwarg.arg)
    return f"def {n.name}({', '.join(args)})"


def simbolos(arbol, prof=0):
    for n in ast.iter_child_nodes(arbol):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield prof, n
            if isinstance(n, ast.ClassDef):
                yield from simbolos(n, prof + 1)


def indice(p):
    lineas = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    print(f"{rel(p)} · {len(lineas)} líneas · {p.stat().st_size // 1024} KB · {tok(p.stat().st_size)}")
    if p.suffix == ".py":
        try:
            arbol = ast.parse("\n".join(lineas))
        except SyntaxError as e:
            sys.exit(f"No se pudo leer: {e}")
        if doc1(arbol):
            print(doc1(arbol))
        for prof, n in simbolos(arbol):
            d = doc1(n)
            print(f"{'  ' * prof}{n.lineno}-{n.end_lineno}  {firma(n)}" + (f" — {d}" if d else ""))
    elif p.suffix == ".md":
        dentro = False
        for i, l in enumerate(lineas, 1):
            if l.startswith("```"):
                dentro = not dentro
            elif l.startswith("#") and not dentro:
                print(f"{'  ' * (len(l) - len(l.lstrip('#')) - 1)}{i}  {l.lstrip('#').strip()}")
    elif p.suffix in (".tsv", ".csv"):
        print("columnas: " + (lineas[0].replace("\t", ", ") if lineas else "(vacío)"))
        print(f"filas: {max(len(lineas) - 1, 0)}")
        print("\n".join(l[:160] for l in lineas[1:4]))
    else:
        print("\n".join(l[:160] for l in lineas[:5]))


def define(nombre):
    hallados = []
    for f in codigo():
        try:
            arbol = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError, ValueError):
            continue
        for n in ast.walk(arbol):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == nombre:
                d = doc1(n)
                hallados.append(f"{rel(f)}:{n.lineno}-{n.end_lineno}  {firma(n)}" + (f" — {d}" if d else ""))
    print("\n".join(hallados[:TOPE]) or f"No hay def {nombre}. Prueba: python3 tools/mapa.py usa {nombre}")


def usa(texto):
    filas = []
    for f in textos():
        nums = [str(i) for i, l in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1) if texto in l]
        if nums:
            filas.append(f"{rel(f)}: {len(nums)}× líneas {', '.join(nums[:8])}{' …' if len(nums) > 8 else ''}")
    print("\n".join(filas[:TOPE]) or f"Nadie menciona «{texto}»")
    if len(filas) > TOPE:
        print(f"… {len(filas) - TOPE} archivos más; afina el texto")


def costo():
    fijo, filas = 0, []
    for nombre in ("CLAUDE.md", "AGENTS.md", ".claude/CLAUDE.md"):
        p = RAIZ / nombre
        if p.exists():
            fijo += p.stat().st_size
            filas.append((p.stat().st_size, f"siempre   {nombre}"))
    for carpeta in ("skills", "agents", "commands"):
        for p in sorted((RAIZ / ".claude" / carpeta).glob("**/*.md")):
            t = p.read_text(encoding="utf-8", errors="ignore")
            cab = t.split("---", 2)[1] if t.startswith("---") else ""
            fijo += len(cab.encode())
            filas.append((len(cab.encode()), f"siempre   {rel(p)} (descripción)"))
            filas.append((p.stat().st_size, f"al usar   {rel(p)}"))
    for p in sorted((RAIZ / ".claude" / "rules").glob("*.md")) + [RAIZ / "MAPA.md"]:
        if p.exists():
            filas.append((p.stat().st_size, f"al leer   {rel(p)}"))
    print(f"Contexto fijo del repo: {fijo / 1024:.1f} KB, {tok(fijo)} por sesión (más el prompt de Claude Code)")
    for n, t in sorted(filas, reverse=True)[:15]:
        print(f"{n / 1024:>5.1f} KB {tok(n):>12}  {t}" + ("  ← grande" if n > 20_000 else ""))
    print("Cada subagente vuelve a cargar el fijo y su propio prompt; un script no carga nada.")


def regenera():
    lineas = ["# Mapa del repo", "",
              "Generado por `python3 tools/mapa.py`. No editar a mano.",
              "Claude: lee esto antes de explorar. Carpeta: `mapa.py <carpeta>` · archivo: `mapa.py <archivo>` · "
              "`mapa.py def <nombre>` · `mapa.py usa <texto>`.", "",
              "| Carpeta | Archivos | Qué hay |", "|---|--:|---|"]
    carpetas = [RAIZ] + sorted(d for d in RAIZ.rglob("*") if d.is_dir() and not ignorar(d)
                               and len(d.relative_to(RAIZ).parts) <= 2)
    for d in carpetas:
        total = sum(1 for f in d.rglob("*") if f.is_file() and not ignorar(f))
        if not total:
            continue
        r = rel(d) or "."
        readme = d / "README.md"
        if d == RAIZ:
            nota = "raíz: " + ", ".join(f.name for f in archivos_de(d) if f.suffix == ".md")
        elif readme.exists():
            nota = primera_linea(readme)
        else:
            nota = ", ".join(f.name for f in archivos_de(d)[:3]) + (" …" if len(archivos_de(d)) > 3 else "")
        enlace = f"[{r}/]({rel(readme)})" if readme.exists() and d != RAIZ else f"`{r}/`"
        lineas.append(f"| {enlace} | {total} | {nota.replace('|', '/')[:110]} |")
    (RAIZ / "MAPA.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"MAPA.md: {len(lineas) - 7} carpetas")


def main():
    a = sys.argv[1:]
    if not a:
        return regenera()
    if a[0] in ("def", "usa") and len(a) > 1:
        return (define if a[0] == "def" else usa)(" ".join(a[1:]))
    if a[0] == "costo":
        return costo()
    p = (RAIZ / a[0]).resolve()
    if p.is_dir():
        return detalle(p)
    if p.is_file():
        return indice(p)
    sys.exit(f"No existe {a[0]}. Uso: mapa.py [carpeta|archivo|def <nombre>|usa <texto>|costo]")


if __name__ == "__main__":
    main()
