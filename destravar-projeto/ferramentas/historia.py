"""Mapa da história de um projeto: o que mudou, quando, em que ramo, e o que foi deixado para trás.

Uso: python3 -I historia.py PROJETO [--json] [--max N]

Lê o histórico do git de todos os ramos (locais e remotos) sem trocar de ramo nem mexer em nada:
quantos commits e ramos existem, quais ramos nunca voltaram ao principal e o que dizem os commits
deles, a linha do tempo por mês, os commits cuja mensagem fala em mudar, trocar, desistir, pausar
ou refazer, os arquivos que existiram e foram apagados, e os documentos de história do projeto
(decisões, planos, registros de mudança, atas) com quantas vezes cada um mudou.

Também lista os documentos de história quando o projeto não é um repositório git.
Isto é o mapa, não a leitura: cada linha apontada ainda precisa ser aberta e entendida.
No fim imprime o bloco de cobertura que o relatorio.json leva em historia.cobertura.
"""
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

PULAR = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache",
         "dist", "build", ".lake"}
RE_DOC_HISTORIA = re.compile(
    r"(changelog|changes|history|historico|historia|news|release|decis|adr|rfc|ata|atas|reuni|meeting|"
    r"retro|postmortem|plano|plan|roadmap|diario|journal|log|notas|notes|status|estado|todo|backlog|"
    r"pendenc|proposta|proposal|spec|especifica|readme)", re.IGNORECASE)
RE_VIRADA = re.compile(
    r"\b(remov\w*|remove[sd]?|revert\w*|abandon\w*|desist\w*|pausa\w*|paus\w*|para[r]? de|desliga\w*|"
    r"mud[ao]\w*|troca\w*|substitu\w*|refaz\w*|refeit\w*|reescrev\w*|rewrite|rewrote|pivot\w*|"
    r"renome\w*|rename[sd]?|migr\w*|deprecat\w*|obsolet\w*|drop(s|ped)?|replace[sd]?|decis\w*|decid\w*|"
    r"volta\w*|recome\w*|redesenh\w*|generaliz\w*|simplific\w*|corta\w*|descart\w*)\b", re.IGNORECASE)
EXT_DOC = {".md", ".txt", ".rst", ".adoc", ".org"}


def git(projeto, *args):
    p = subprocess.run(["git", "-c", "safe.directory=*", "-C", str(projeto), *args],
                       capture_output=True, text=True, errors="replace")
    return p.stdout if p.returncode == 0 else None


def eh_git(projeto):
    return git(projeto, "rev-parse", "--is-inside-work-tree") is not None and (Path(projeto) / ".git").exists()


def ramos(projeto):
    saida = git(projeto, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes") or ""
    nomes = set()
    for ref in saida.split():
        if ref.endswith("/HEAD"):
            continue
        if ref.startswith("refs/heads/"):
            nomes.add(ref.removeprefix("refs/heads/"))
        elif ref.startswith("refs/remotes/"):
            nomes.add(ref.removeprefix("refs/remotes/").split("/", 1)[-1])
    return sorted(nomes)


def ref_de(projeto, nome):
    for cand in (f"refs/heads/{nome}", *[f"refs/remotes/{r}/{nome}" for r in (git(projeto, "remote") or "").split()]):
        if git(projeto, "rev-parse", "--verify", "-q", cand):
            return cand
    return None


def principal(projeto):
    atual = (git(projeto, "symbolic-ref", "--short", "-q", "HEAD") or "").strip()
    for nome in (atual, "main", "master", "trunk", "develop"):
        if nome and ref_de(projeto, nome):
            return nome
    return None


def docs_de_historia(projeto):
    raiz = Path(projeto)
    achados = []
    for pasta, sub, nomes in os.walk(raiz):
        sub[:] = sorted(s for s in sub if s not in PULAR)
        for nome in sorted(nomes):
            p = Path(pasta) / nome
            if p.suffix.lower() in EXT_DOC and RE_DOC_HISTORIA.search(p.stem):
                achados.append(p.relative_to(raiz).as_posix())
    return achados


def mapear(projeto, maximo=60):
    projeto = Path(projeto).resolve()
    if not projeto.is_dir():
        sys.exit(f"pasta não encontrada: {projeto}")
    r = {"projeto": str(projeto), "git": eh_git(projeto), "documentos_de_historia_atuais": docs_de_historia(projeto)}
    if not r["git"]:
        r["cobertura"] = {"git": False, "commits": 0, "ramos": [], "raso": False}
        return r
    raso = (git(projeto, "rev-parse", "--is-shallow-repository") or "").strip() == "true"
    todos = ramos(projeto)
    princ = principal(projeto)
    total = int((git(projeto, "rev-list", "--all", "--count") or "0").strip() or 0)
    r["cobertura"] = {"git": True, "commits": total, "ramos": todos, "raso": raso}
    r["ramo_principal"] = princ

    linhas = (git(projeto, "log", "--all", "--date=short", "--format=%h%x09%ad%x09%s") or "").splitlines()
    meses = Counter(l.split("\t")[1][:7] for l in linhas if l.count("\t") >= 2)
    r["linha_do_tempo"] = dict(sorted(meses.items()))
    if linhas:
        r["primeiro_commit"], r["ultimo_commit"] = linhas[-1], linhas[0]

    r["ramos_fora_do_principal"] = []
    if princ:
        ref_p = ref_de(projeto, princ)
        for nome in todos:
            ref = ref_de(projeto, nome)
            if not ref or nome == princ:
                continue
            so_dele = (git(projeto, "log", "--date=short", "--format=%h%x09%ad%x09%s", f"{ref_p}..{ref}") or "").splitlines()
            if so_dele:
                r["ramos_fora_do_principal"].append({"ramo": nome, "commits_que_nao_voltaram": len(so_dele),
                                                     "commits": so_dele[:maximo]})

    r["commits_de_mudanca_de_rumo"] = [l for l in linhas if RE_VIRADA.search(l.split("\t", 2)[-1])][:maximo]

    apagados = (git(projeto, "log", "--all", "--diff-filter=D", "--name-only", "--format=") or "").split()
    r["arquivos_apagados_na_historia"] = sorted(set(apagados))[:maximo * 3]
    todos_doc = (git(projeto, "log", "--all", "--name-only", "--format=") or "").split()
    vezes = Counter(c for c in todos_doc if Path(c).suffix.lower() in EXT_DOC and RE_DOC_HISTORIA.search(Path(c).stem))
    r["documentos_de_historia_no_tempo"] = [{"arquivo": c, "versoes": n, "existe_hoje": (projeto / c).is_file()}
                                            for c, n in vezes.most_common(maximo)]
    mexidos = Counter(c for c in todos_doc)
    r["arquivos_mais_mexidos"] = [{"arquivo": c, "commits": n} for c, n in mexidos.most_common(20)]
    return r


def imprimir(r):
    print(f"Projeto: {r['projeto']}")
    if not r["git"]:
        print("Não é um repositório git: a história vem só dos documentos.")
    else:
        c = r["cobertura"]
        print(f"Commits em todos os ramos: {c['commits']}   Ramos: {len(c['ramos'])}   Principal: {r.get('ramo_principal')}")
        if c["raso"]:
            print("ATENÇÃO: clone raso, a história está cortada. Aprofunde (git fetch --unshallow) ou declare em cobertura.fora.")
        if r.get("primeiro_commit"):
            print(f"Primeiro: {r['primeiro_commit']}\nÚltimo:   {r['ultimo_commit']}")
        print("Linha do tempo (commits por mês): " + ", ".join(f"{m}={n}" for m, n in r["linha_do_tempo"].items()))
        print(f"\nRamos com trabalho que não voltou ao principal ({len(r['ramos_fora_do_principal'])}), ler todos:")
        for b in r["ramos_fora_do_principal"]:
            print(f"  {b['ramo']}: {b['commits_que_nao_voltaram']} commits")
            for l in b["commits"]:
                print(f"      {l}")
        print(f"\nCommits que falam em mudar, trocar, pausar, desistir ou refazer ({len(r['commits_de_mudanca_de_rumo'])}):")
        for l in r["commits_de_mudanca_de_rumo"]:
            print(f"  {l}")
        print(f"\nArquivos que existiram e foram apagados ({len(r['arquivos_apagados_na_historia'])}):")
        for a in r["arquivos_apagados_na_historia"]:
            print(f"  {a}")
        print("\nDocumentos de história e quantas versões tiveram:")
        for d in r["documentos_de_historia_no_tempo"]:
            print(f"  {d['arquivo']}: {d['versoes']} versões{'' if d['existe_hoje'] else ' (não existe mais)'}")
        print("\nArquivos mais mexidos: " + ", ".join(f"{d['arquivo']}={d['commits']}" for d in r["arquivos_mais_mexidos"]))
    print("\nDocumentos de história no estado atual: " + (", ".join(r["documentos_de_historia_atuais"]) or "nenhum"))
    print("\nBloco para historia.cobertura do relatorio.json:")
    print(json.dumps(r["cobertura"], ensure_ascii=False))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--json"]
    maximo = 60
    if "--max" in args:
        i = args.index("--max")
        maximo = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    res = mapear(args[0], maximo)
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1, ensure_ascii=False))
    else:
        imprimir(res)
