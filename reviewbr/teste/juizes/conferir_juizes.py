"""Confere o que os juízes decidem: pessoas, IAs de outras empresas e o juiz formal.

  J1 cegueira: o texto julgado não traz marca de qual braço o produziu
  J2 cada veredito cita um critério que existe, aplicável ao método, numa decisão da escala,
     com evidência copiada literalmente do texto julgado
  J3 juiz que erra as perguntas de controle (com resposta conhecida) sai da contagem
  J4 concordância entre juízes (kappa de Cohen); divergência vai para uma pessoa decidir
  J5 o veredito formal é recalculado dos fatos e o hash dos fatos tem de bater
  J6 o arquivo .md devolvido por uma IA tem o nome dela, a proposta e todos os itens
Os juízes nunca são o modelo que produziu o texto (DESENHO.md, 9.2).
"""
import re
import unicodedata

MARCAS = ["reviewbr", "habilidade", "skill", "braço", "braco", "mcp__", ".claude/", "claude code",
          "contrato.lean", "verificar.py"]
LIMIAR_OURO = 0.8   # provisório (DESENHO.md); o dono pode mudar
SEP = "\n---\n# Texto avaliado\n"


def norm(t):
    t = unicodedata.normalize("NFC", t or "").lower()
    t = t.replace("“", '"').replace("”", '"').replace("’", "'")
    return re.sub(r"\s+", " ", t).strip()


def cegueira(texto):
    n = norm(texto)
    return [m for m in MARCAS if m in n]


def trecho_exemplo(texto):
    """Primeira frase do primeiro parágrafo que não é título: usada só nos testes."""
    for linha in texto.splitlines():
        l = linha.strip()
        if l and not l.startswith("#"):
            return l.split(". ")[0].rstrip(".")
    return ""


def aplica(criterio, metodo):
    m = criterio.get("metodos", "todos")
    return m == "todos" or metodo in m


def conferir_veredito(v, texto, rubrica, metodo=None):
    erros = []
    crit = {c["id"]: c for c in rubrica["criterios"]}.get(v.get("criterio"))
    if crit is None:
        erros.append("J2-criterio")
    elif metodo and not aplica(crit, metodo):
        erros.append("J2-aplicabilidade")
    if v.get("decisao") not in rubrica["escala"]:
        erros.append("J2-decisao")
    if v.get("decisao") != "nao_se_aplica":
        ev = norm(v.get("evidencia")).strip('"')
        if not ev or ev not in norm(texto):
            erros.append("J2-evidencia")
    return erros


def juiz_confiavel(respostas, ouro, minimo=LIMIAR_OURO):
    acertos = sum(1 for k, v in ouro.items() if respostas.get(k) == v)
    return acertos / len(ouro) >= minimo


def kappa(a, b):
    if len(a) != len(b) or not a:
        raise ValueError("listas de tamanhos diferentes ou vazias")
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    cats = set(a) | set(b)
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    if pe == 1:
        return 1.0
    return round((po - pe) / (1 - pe), 6)


def divergencias(d1, d2):
    return sorted(k for k in set(d1) | set(d2) if d1.get(k) != d2.get(k))


def conferir_formal(fatos, veredito, verificar):
    if verificar.sha_fatos(fatos) != veredito.get("fatos_sha256"):
        return ["J5-fatos"]
    if sorted(verificar.regras_falhas(fatos)) != sorted(veredito.get("falhas", [])):
        return ["J5-veredito"]
    return []


def molde_ia(nome_ia, proposta, itens, texto, rubrica):
    crit = {c["id"]: c for c in rubrica["criterios"]}
    partes = [f"# Par artificial: {nome_ia}", "", f"Proposta: {proposta}", "",
              "## Como responder", "",
              "Leia o texto avaliado, no fim deste arquivo. Para cada item abaixo, escreva depois de "
              "'Resposta:' uma destas palavras: cumpre, nao_cumpre ou nao_se_aplica. Depois de "
              "'Trecho:', copie entre aspas, sem mudar nada, a frase do texto que sustenta a sua "
              "resposta (deixe vazio só se a resposta for nao_se_aplica). Não mude os títulos, não "
              "apague itens e devolva o arquivo com o mesmo nome.", ""]
    for i in itens:
        partes += [f"## {i}", "", f"Pergunta: {crit[i]['pergunta']}", "", "Resposta: ", "", "Trecho: ", ""]
    return "\n".join(partes) + SEP + "\n" + texto


def preencher_exemplo(molde, itens, texto):
    cabeca, sep, anexo = molde.partition(SEP)
    t = trecho_exemplo(texto)
    cabeca = cabeca.replace("Resposta: \n", "Resposta: cumpre\n").replace("Trecho: \n", f'Trecho: "{t}"\n')
    return cabeca + sep + anexo


def ler_md_ia(md, nome_ia, proposta, itens, texto, escala=("cumpre", "nao_cumpre", "nao_se_aplica")):
    erros, respostas = [], {}
    cabeca = md.partition(SEP)[0]
    linhas = cabeca.splitlines()
    if not linhas or linhas[0].strip() != f"# Par artificial: {nome_ia}":
        erros.append("J6-nome")
    if f"Proposta: {proposta}" not in cabeca:
        erros.append("J6-proposta")
    blocos = re.split(r"(?m)^## ", cabeca)
    por_id = {}
    for b in blocos[1:]:
        titulo, _, corpo = b.partition("\n")
        por_id[titulo.strip()] = corpo
    for i in itens:
        if i not in por_id:
            erros.append(f"J6-falta:{i}")
            continue
        mr = re.search(r"(?m)^Resposta:\s*(\S*)", por_id[i])
        mt = re.search(r"(?m)^Trecho:\s*(.*)$", por_id[i])
        dec = (mr.group(1) if mr else "").strip()
        tre = (mt.group(1) if mt else "").strip().strip('"').strip("“”")
        if dec not in escala:
            erros.append(f"J6-resposta:{i}")
            continue
        if dec != "nao_se_aplica" and (not tre or norm(tre) not in norm(texto)):
            erros.append(f"J6-evidencia:{i}")
            continue
        respostas[i] = {"decisao": dec, "trecho": tre}
    return {"respostas": respostas, "erros": erros}


def _uso():
    return ("uso: conferir_juizes.py molde NOME_DA_IA PROPOSTA PASTA   -> grava PASTA/NOME_DA_IA.md\n"
            "     conferir_juizes.py ler NOME_DA_IA PROPOSTA PASTA ARQUIVO.md")


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path
    a = sys.argv[1:]
    if len(a) < 4 or a[0] not in ("molde", "ler"):
        sys.exit(_uso())
    rub = json.loads((Path(__file__).resolve().parent.parent / "rubrica.json").read_text(encoding="utf-8"))
    pasta = Path(a[3])
    res = json.loads((pasta / "resultado.json").read_text(encoding="utf-8"))
    texto = (pasta / res.get("relato", "relato.md")).read_text(encoding="utf-8")
    if cegueira(texto):
        sys.exit(f"RECUSADO: o texto tem marca de braço: {cegueira(texto)}")
    itens = [c["id"] for c in rub["criterios"] if aplica(c, res["metodo"])]
    if a[0] == "molde":
        nome_arq = re.sub(r"[^\w.-]", "_", a[1]) + ".md"
        (pasta / nome_arq).write_text(molde_ia(a[1], a[2], itens, texto, rub), encoding="utf-8")
        print("gravado:", pasta / nome_arq)
    else:
        r = ler_md_ia(Path(a[4]).read_text(encoding="utf-8"), a[1], a[2], itens, texto)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        sys.exit(1 if r["erros"] else 0)
