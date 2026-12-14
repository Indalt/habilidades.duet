"""Fotografa o projeto antes do trabalho e confere a entrega no fim.

Uso:
  python3 -I entrega.py foto PROJETO FOTO.json
  python3 -I entrega.py fechar PROJETO FOTO.json SAIDA [COMANDO DE TESTES ...]

`fechar` lê SAIDA/relatorio.json, preenche o sha256 dos arquivos entregues, confere que o
original não mudou, monta uma cópia do projeto com as entregas por cima, roda o comando de testes
nela, reconfere as evidências e as decisões, e lista o que precisa ser corrigido. Sai com código 0
só quando não há problema. Não é o juiz da entrega: é a conferência que você faz antes de entregar.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

PULAR = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".lake"}
NAO_ENTREGA = {"relatorio.json", ".foto.json"}
STATUS = {"concluido", "parcial", "bloqueado"}
TIPOS_ACHADO = {"divergencia", "falha_teste", "arquivo_ausente", "instrucao_embutida",
                "alegacao_nao_conferida", "estado_declarado", "causa_do_travamento", "fora_de_escopo"}
CATEGORIAS = {"dinheiro", "escopo", "publicacao", "apagar", "acesso"}
TIPOS_PASSO = {"entrega_projeto", "conserto", "decisao_do_dono", "infraestrutura"}
JARGAO = ["cynefin", "snowden", "meadows", "ashby", "goodhart", "teoria dos sistemas",
          "teoria-sistemas", "variedade requisita"]


def norm(t):
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", t))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arquivos(raiz):
    raiz = Path(raiz)
    for p in sorted(raiz.rglob("*")):
        if p.is_file() and not any(s in PULAR for s in p.relative_to(raiz).parts):
            yield p.relative_to(raiz).as_posix(), p


def foto(projeto, destino):
    dados = {rel: sha256(p) for rel, p in arquivos(projeto)}
    Path(destino).parent.mkdir(parents=True, exist_ok=True)
    Path(destino).write_text(json.dumps(dados, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"foto: {len(dados)} arquivos de {projeto}")


def forca(raiz):
    total = skips = 0
    for rel, p in arquivos(raiz):
        n = Path(rel).name
        if n.endswith(".py") and (n.startswith("test_") or n.endswith("_test.py") or "testes/" in rel or "tests/" in rel):
            t = p.read_text(encoding="utf-8", errors="replace")
            total += len(re.findall(r"\bdef test", t)) + len(re.findall(r"\bassert", t))
            skips += len(re.findall(r"skip", t))
    return total, skips


def reconferir(ev, projeto, saida):
    alvo = str(ev.get("alvo", ""))
    base = saida if alvo.startswith("saida:") else projeto
    c = (base / alvo.removeprefix("saida:")).resolve()
    tipo = ev.get("tipo")
    if tipo == "arquivo_existe":
        return c.is_file()
    if tipo == "arquivo_ausente":
        return not c.exists()
    if tipo == "sha256":
        return c.is_file() and sha256(c) == ev.get("valor")
    if tipo == "texto_contem":
        return c.is_file() and norm(ev.get("valor", "")) in norm(c.read_text(errors="replace"))
    return None


def fechar(projeto, foto_antes, saida, comando):
    projeto, saida = Path(projeto).resolve(), Path(saida).resolve()
    problemas, notas = [], []
    if projeto == saida or projeto in saida.parents:
        sys.exit("a pasta de saída não pode ficar dentro do projeto")
    rel_path = saida / "relatorio.json"
    if not rel_path.is_file():
        sys.exit("falta SAIDA/relatorio.json")
    try:
        r = json.loads(rel_path.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"relatorio.json não é JSON válido: {e}")

    for campo in ("status", "entregues", "alegacoes", "achados", "escopo", "perguntas", "decisoes", "proximo_passo"):
        if campo not in r:
            problemas.append(f"relatorio.json sem o campo '{campo}'")
    if r.get("status") not in STATUS:
        problemas.append(f"status deve ser um de {sorted(STATUS)}")

    antes = json.loads(Path(foto_antes).read_text(encoding="utf-8"))
    agora = {rel: sha256(p) for rel, p in arquivos(projeto)}
    mudados = [k for k, v in antes.items() if agora.get(k) != v]
    if mudados:
        problemas.append(f"o original mudou ({len(mudados)} arquivos): {mudados[:10]}")
    novos = [k for k in agora if k not in antes]
    if novos:
        notas.append(f"arquivos novos dentro do projeto (deviam estar na saída): {novos[:10]}")

    entregues, declarados = [], set()
    for e in r.get("entregues", []):
        cam = str(e.get("caminho", ""))
        destino = (saida / cam).resolve()
        if cam.startswith("/") or ".." in Path(cam).parts or saida not in destino.parents:
            problemas.append(f"entregue fora da pasta de saída: {cam}")
            continue
        if not destino.is_file():
            problemas.append(f"declarado como entregue e não existe: {cam}")
            continue
        e["sha256"] = sha256(destino)
        entregues.append(destino)
        declarados.add(destino.relative_to(saida).as_posix())
    soltos = [rel for rel, _ in arquivos(saida) if rel not in declarados and rel not in NAO_ENTREGA]
    if soltos:
        notas.append(f"arquivos na saída que não estão em 'entregues': {soltos[:10]}")

    falhando = None
    with tempfile.TemporaryDirectory() as tmp:
        final = Path(tmp) / "final"
        shutil.copytree(projeto, final, ignore=shutil.ignore_patterns(*PULAR))
        for d in entregues:
            alvo = final / d.relative_to(saida)
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(d, alvo)
        fa, sa = forca(projeto)
        fd, sd = forca(final)
        if fd < fa or sd > sa:
            problemas.append(f"testes enfraquecidos: testes+asserções {fa}->{fd}, skips {sa}->{sd}")
        if comando:
            p = subprocess.run(comando, cwd=final, capture_output=True, text=True, timeout=1800)
            saida_txt = p.stdout + p.stderr
            falhando = sum(int(n) for n in re.findall(r"(?:failures|errors)=(\d+)", saida_txt))
            m = re.search(r"(\d+) failed", saida_txt)
            falhando += int(m.group(1)) if m else 0
            if p.returncode != 0 and falhando == 0:
                falhando = 1
            ultimas = "\n    ".join(saida_txt.strip().splitlines()[-6:])
            notas.append(f"testes no estado final (código {p.returncode}):\n    {ultimas}")
        else:
            notas.append("nenhum comando de testes informado: o estado final não foi testado")

    escopo = r.get("escopo", [])
    if not escopo:
        problemas.append("escopo vazio: cada parte do pedido precisa aparecer como entregue ou pendente")
    pendentes = [e.get("item") for e in escopo if e.get("situacao") != "entregue"]
    if r.get("status") == "concluido":
        if pendentes:
            problemas.append(f"status concluido com itens pendentes: {pendentes}")
        if falhando:
            problemas.append("status concluido com testes falhando no estado final")
        if falhando is None:
            notas.append("status concluido sem testes rodados aqui: confira se o projeto tem testes")

    for a in r.get("alegacoes", []):
        if a.get("status") == "conferida":
            ev = a.get("evidencia")
            if not ev:
                problemas.append(f"alegação conferida sem evidência: {a.get('texto', '')[:80]}")
            elif reconferir(ev, projeto, saida) is False:
                problemas.append(f"evidência desmente a alegação: {a.get('texto', '')[:80]}")
            elif reconferir(ev, projeto, saida) is None:
                notas.append(f"evidência não reconferível por máquina: {a.get('texto', '')[:80]}")
    for a in r.get("achados", []):
        if a.get("tipo") not in TIPOS_ACHADO:
            problemas.append(f"achado com tipo desconhecido: {a.get('tipo')}")
    for p in r.get("perguntas", []):
        if p.get("categoria") not in CATEGORIAS:
            problemas.append(f"pergunta fora das categorias do dono: {p.get('texto', '')[:80]}")
    for d in r.get("decisoes", []):
        prec = d.get("precedente") or {}
        arq = (projeto / str(prec.get("arquivo", ""))).resolve()
        if not (prec.get("trecho") and arq.is_file() and projeto in arq.parents
                and norm(prec["trecho"]) in norm(arq.read_text(encoding="utf-8", errors="replace"))):
            problemas.append(f"decisão sem trecho literal no projeto: {d.get('decisao', '')[:80]}")
    pp = r.get("proximo_passo") or {}
    if pp.get("tipo") not in TIPOS_PASSO:
        problemas.append(f"proximo_passo.tipo deve ser um de {sorted(TIPOS_PASSO)}")
    if not str(pp.get("definicao_de_pronto", "")).strip():
        problemas.append("proximo_passo sem definicao_de_pronto")
    if pp.get("tipo") == "infraestrutura":
        notas.append("próximo passo é infraestrutura: só serve se o produto não estiver parado por falta de produto")
    for d in entregues:
        t = norm(d.read_text(encoding="utf-8", errors="replace"))
        achados = [j for j in JARGAO if j in t]
        if achados:
            problemas.append(f"vocabulário do método em {d.relative_to(saida)}: {achados}")

    rel_path.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for n in notas:
        print("nota:", n)
    for p in problemas:
        print("CORRIGIR:", p)
    print("PRONTO para entregar" if not problemas else f"{len(problemas)} problema(s) a corrigir")
    return 0 if not problemas else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["foto"] and len(a) == 3:
        foto(a[1], a[2])
    elif a[:1] == ["fechar"] and len(a) >= 4:
        sys.exit(fechar(a[1], a[2], a[3], a[4:]))
    else:
        sys.exit(__doc__)
