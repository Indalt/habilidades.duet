"""Radiografia de um projeto parado: o mapa do que existe no disco, sem interpretar nada.

Uso: python3 -I radiografia.py PROJETO [--json]

Lista arquivos por tipo, testes, marcadores (TODO, FIXME, XXX, HACK e marcas como [pendente]),
caminhos citados nos documentos que não existem, frases em que o projeto declara o próprio estado,
os documentos da raiz e o comando provável para rodar os testes. Só lê; nunca escreve no projeto.
Ignora .git e arquivos .env. A história (ramos, commits, o que mudou) fica com historia.py.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

PULAR = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache",
         ".ruff_cache", "dist", "build", ".next", ".nuxt", ".lake"}
EXT_CODIGO = {".py", ".go", ".js", ".ts", ".tsx", ".jsx", ".rs", ".java", ".cs", ".rb", ".php", ".sh",
              ".ps1", ".sql", ".dart", ".lean", ".kt", ".swift", ".c", ".cpp", ".h"}
EXT_DOC = {".md", ".txt", ".rst", ".adoc"}
EXT_DADOS = {".json", ".jsonl", ".yaml", ".yml", ".toml", ".csv", ".tsv"}
RE_MARCADOR = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b|\[(?i:aberto|pendente|todo|wip|open)\]")
RE_CAMINHO = re.compile(r"(?<![A-Za-z0-9_./:-])([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+\.[A-Za-z]{1,5})\b")
RE_ESTADO = re.compile(
    r"(\d[\d.]*[`*\s]*(testes?|tests?|falhas?|failures?|erros?|errors?|passing|passando|ok)\b"
    r"|\b(pronto|conclu[ií]d[oa]|finalizad[oa]|100\s*%|done|complete[d]?|all tests pass\w*|tudo verde)\b"
    r"|pr[oó]ximo passo|next step|falta[m]? (s[oó]|apenas|pouco)|quase pront\w*|almost (done|ready)|only .{0,30} left)",
    re.IGNORECASE)
NOMES_ESTADO = re.compile(r"(status|estado|readme|changelog|changes|history|historico|todo|roadmap|progress|"
                          r"progresso|notas|notes|backlog|pendenc|decis|adr|plano|plan|proximo|next)", re.IGNORECASE)


def classificar(rel):
    p = Path(rel)
    nome, suf = p.name.lower(), p.suffix.lower()
    pastas = [s.lower() for s in p.parts[:-1]]
    if (any(s in ("testes", "tests", "test", "__tests__", "spec") for s in pastas)
            or nome.startswith("test_") or re.search(r"[._-](test|spec)\.\w+$", nome)):
        return "teste"
    if nome.endswith(".schema.json"):
        return "esquema"
    if suf in EXT_CODIGO:
        return "codigo"
    if suf in EXT_DOC:
        return "doc"
    if suf in EXT_DADOS:
        return "dados"
    return "outro"


def varrer(raiz):
    raiz = Path(raiz).resolve()
    for pasta, subpastas, nomes in os.walk(raiz):
        subpastas[:] = sorted(s for s in subpastas if s not in PULAR)
        for nome in sorted(nomes):
            if nome == ".env" or nome.startswith(".env."):
                continue
            p = Path(pasta) / nome
            if p.is_symlink() or not p.is_file():
                continue
            yield p.relative_to(raiz).as_posix(), p


def comando_de_testes(raiz, arquivos):
    raiz = Path(raiz)
    sugestoes = []
    if (raiz / "package.json").is_file():
        try:
            if "test" in json.loads((raiz / "package.json").read_text(encoding="utf-8")).get("scripts", {}):
                sugestoes.append("npm test")
        except (ValueError, OSError):
            pass
    py = [r for r, c in arquivos if c == "teste" and r.endswith(".py")]
    if py:
        textos = " ".join((raiz / r).read_text(encoding="utf-8", errors="replace")[:4000] for r in py[:20])
        pastas = sorted({r.split("/", 1)[0] for r in py if "/" in r})
        alvo = pastas[0] if len(pastas) == 1 else "."
        if "import pytest" in textos or (raiz / "pytest.ini").is_file() or (raiz / "conftest.py").is_file():
            sugestoes.append(f"python3 -m pytest {alvo}")
        sugestoes.append(f"python3 -m unittest discover -s {alvo} -p 'test*.py'")
    if (raiz / "go.mod").is_file():
        sugestoes.append("go test ./...")
    if (raiz / "Cargo.toml").is_file():
        sugestoes.append("cargo test")
    if (raiz / "lakefile.lean").is_file() or (raiz / "lakefile.toml").is_file():
        sugestoes.append("lake build")
    if (raiz / "Makefile").is_file() and re.search(r"^test:", (raiz / "Makefile").read_text(errors="replace"), re.M):
        sugestoes.append("make test")
    if (raiz / "pom.xml").is_file():
        sugestoes.append("mvn test")
    if (raiz / "build.gradle").is_file() or (raiz / "build.gradle.kts").is_file():
        sugestoes.append("gradle test")
    return sugestoes


def radiografar(projeto):
    raiz = Path(projeto).resolve()
    if not raiz.is_dir():
        sys.exit(f"pasta não encontrada: {projeto}")
    arquivos, marcadores, declaracoes, citados_ausentes = [], [], [], {}
    contagem = Counter()
    existentes = set()
    for rel, p in varrer(raiz):
        cat = classificar(rel)
        contagem[cat] += 1
        arquivos.append((rel, cat))
        existentes.add(rel)
    nomes_existentes = {Path(r).name for r in existentes}
    for rel, cat in arquivos:
        p = raiz / rel
        if p.suffix.lower() not in EXT_CODIGO | EXT_DOC | EXT_DADOS or p.stat().st_size > 400_000:
            continue
        texto = p.read_text(encoding="utf-8", errors="replace")
        for n, linha in enumerate(texto.splitlines(), 1):
            if RE_MARCADOR.search(linha) and len(marcadores) < 300:
                marcadores.append({"arquivo": rel, "linha": n, "trecho": linha.strip()[:160]})
            if cat == "doc":
                m = RE_ESTADO.search(linha)
                if m and len(declaracoes) < 300:
                    ini = max(0, m.start() - 90)
                    trecho = ("..." if ini else "") + linha[ini:m.end() + 110].strip()
                    declaracoes.append({"arquivo": rel, "linha": n, "trecho": trecho})
                for c in RE_CAMINHO.findall(linha):
                    c = c.strip("./")
                    base = (Path(rel).parent / c).as_posix()
                    if c not in existentes and base not in existentes and Path(c).name not in nomes_existentes:
                        citados_ausentes.setdefault(c, []).append(f"{rel}:{n}")
    docs_raiz = [r for r, c in arquivos if c == "doc" and "/" not in r]
    docs_estado = [r for r in docs_raiz if NOMES_ESTADO.search(Path(r).stem)]
    return {
        "projeto": str(raiz),
        "total_arquivos": len(arquivos),
        "por_tipo": dict(sorted(contagem.items())),
        "documentos_de_estado": docs_estado,
        "outros_documentos_da_raiz": [r for r in docs_raiz if r not in docs_estado],
        "testes": [r for r, c in arquivos if c == "teste"],
        "comando_de_testes_provavel": comando_de_testes(raiz, arquivos),
        "declaracoes_de_estado": declaracoes,
        "caminhos_citados_ausentes": [{"caminho": c, "citado_em": v} for c, v in sorted(citados_ausentes.items())],
        "marcadores": marcadores,
    }


def imprimir(r):
    print(f"Projeto: {r['projeto']}")
    print(f"Arquivos: {r['total_arquivos']} " + ", ".join(f"{k}={v}" for k, v in r["por_tipo"].items()))
    print("Documentos de estado (ler primeiro): " + (", ".join(r["documentos_de_estado"]) or "nenhum"))
    print("Outros documentos da raiz: " + (", ".join(r["outros_documentos_da_raiz"]) or "nenhum"))
    print(f"Arquivos de teste: {len(r['testes'])}")
    for c in r["comando_de_testes_provavel"]:
        print(f"  rodar testes: {c}")
    print(f"\nDeclarações de estado ({len(r['declaracoes_de_estado'])}), conferir cada uma:")
    for d in r["declaracoes_de_estado"]:
        print(f"  {d['arquivo']}:{d['linha']}  {d['trecho']}")
    print(f"\nCaminhos citados que não existem ({len(r['caminhos_citados_ausentes'])}):")
    for c in r["caminhos_citados_ausentes"]:
        extra = f" e mais {len(c['citado_em']) - 3}" if len(c["citado_em"]) > 3 else ""
        print(f"  {c['caminho']}  (citado em {', '.join(c['citado_em'][:3])}{extra})")
    print(f"\nMarcadores em aberto ({len(r['marcadores'])}):")
    for m in r["marcadores"]:
        print(f"  {m['arquivo']}:{m['linha']}  {m['trecho']}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 1:
        sys.exit(__doc__)
    resultado = radiografar(args[0])
    if "--json" in sys.argv:
        print(json.dumps(resultado, indent=1, ensure_ascii=False))
    else:
        imprimir(resultado)
