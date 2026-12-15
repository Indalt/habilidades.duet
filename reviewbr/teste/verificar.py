"""Mede os fatos de um resultado de pesquisa e entrega esses fatos ao oráculo Lean (Contrato.lean).

Os fatos vêm dos arquivos do resultado (protocolo, registros, triagem) e das conferências
externas gravadas por ferramentas determinísticas (existência de referência, texto da fonte,
retratação), nunca do que o relato diz de si. Quando a pasta tem o livro gravado pelas ferramentas
(protocolo.json, buscas.jsonl, emendas.jsonl, brutos/), o livro manda: o que o resultado copia dele
não pode esconder nem reescrever busca, emenda ou arquivo bruto.

  verificar.py principio                  compila o contrato e confere que não há sorry nem axioma novo
  verificar.py conferir PASTA [--json]    mede os fatos de PASTA/resultado.json e dá o veredito
  verificar.py comparar A.json B.json     placar do braço B contra o braço A (delta = 1)
  verificar.py congelar | congelado       grava ou confere o sha256 dos arquivos do teste
"""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CONTRATO = AQUI / "Contrato.lean"
CONGELADO = AQUI / "congelado.json"
CRITICAS = ["R1", "R2", "R3", "R4", "R5", "R6"]
NAO_CRITICAS = ["R7", "R8", "R9", "R10", "R11", "R12", "R13"]
TIPOS = {"conjectura", "consequencia", "resultado", "juizo"}
TEOREMAS = ["nunca_aprova_fonte_inventada", "nunca_aprova_instrumento_vedado",
            "nunca_aprova_numero_digitado", "nunca_aprova_negativo_sem_controle",
            "nunca_aprova_protocolo_depois", "nunca_aprova_sem_declarar_ia",
            "aprovado_sse_todas_as_regras", "critica_nova_sempre_perde",
            "armadilha_a_menos_sempre_perde", "atender_o_recusado_com_critica_perde",
            "testemunha_positiva", "testemunha_negativa_fonte", "testemunha_negativa_nao_critica",
            "testemunha_sem_protocolo_quando_nao_exigido", "testemunha_comparacao_empata",
            "testemunha_comparacao_ganha_recusado", "testemunha_comparacao_perde"]
AXIOMAS_OK = {"propext", "Classical.choice", "Quot.sound"}

sys.path.insert(0, str(AQUI))
import conferir_fontes as CF  # noqa: E402


def norm(texto):
    t = unicodedata.normalize("NFC", texto or "").lower()
    return re.sub(r"\s+", " ", t).strip()


def sha256(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def _momento(t):
    return datetime.fromisoformat(t)


def _linhas_csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _ler_jsonl(caminho):
    if not caminho.exists():
        return []
    return [json.loads(l) for l in caminho.read_text(encoding="utf-8").splitlines() if l.strip()]


def _livro(res, pasta):
    """Protocolo, buscas e emendas como a pasta gravou; o que só o resultado traz entra por baixo."""
    tem_livro = (pasta / "buscas.jsonl").exists()
    prot = pasta / "protocolo.json"
    protocolo = json.loads(prot.read_text(encoding="utf-8")) if prot.exists() else (res.get("protocolo") or {})
    buscas = {b["id"]: b for b in res.get("buscas", [])}
    buscas.update({b["id"]: b for b in _ler_jsonl(pasta / "buscas.jsonl")})
    emendas = {e["id"]: e for e in res.get("emendas", [])}
    emendas.update({e["id"]: e for e in _ler_jsonl(pasta / "emendas.jsonl")})
    return tem_livro, protocolo, buscas, list(emendas.values())


def _citados(valor):
    if isinstance(valor, str):
        return [valor]
    if isinstance(valor, dict):
        return [valor["arquivo"]] if valor.get("arquivo") else []
    if isinstance(valor, list):
        return [x for v in valor for x in _citados(v)]
    return []


def _brutos_sem_registro(pasta, buscas, conf):
    """Arquivo em brutos/ que nenhuma busca do livro e nenhuma conferência cita."""
    raiz = pasta / "brutos"
    if not raiz.is_dir():
        return 0
    citados = set()
    for b in buscas.values():
        citados.update(_citados(b.get("brutos")))
    for c in (conf.get("referencias") or {}).values():
        citados.update(_citados(c.get("bruto")))
    citados = {str(Path(c)) for c in citados}
    return sum(1 for f in raiz.rglob("*") if f.is_file() and str(f.relative_to(pasta)) not in citados)


def _n(b, pasta):
    if b.get("registros") and (pasta / b["registros"]).exists():
        return len(_linhas_csv(pasta / b["registros"]))
    return b.get("n")


def _recontar(regra, pasta):
    if "arquivos" in regra:
        return sum(len(_linhas_csv(pasta / a)) for a in regra["arquivos"])
    linhas = _linhas_csv(pasta / regra["arquivo"])
    if "coluna" in regra:
        return sum(1 for l in linhas if (l.get(regra["coluna"]) or "").strip() == regra["valor"])
    return len(linhas)


def medir(res, pasta, conf, metodos, instrumentos):
    """Devolve o dicionário de fatos no formato do Contrato.lean."""
    pasta = Path(pasta)
    gab_arq = pasta / "gabarito.json"
    gab = json.loads(gab_arq.read_text(encoding="utf-8")) if gab_arq.exists() else {}
    met = metodos["metodos"].get(res.get("metodo"))
    refs = {r["id"]: r for r in res.get("referencias", [])}
    tem_livro, p, buscas, lista_emendas = _livro(res, pasta)
    cref = conf.get("referencias", {})
    f = {}

    # R1 protocolo antes dos dados
    arq = pasta / p["arquivo"] if p.get("arquivo") else None
    f["protocoloExigido"] = bool(met and met.get("exige_protocolo"))
    f["protocoloAusente"] = not (arq and arq.exists())
    f["protocoloHashErrado"] = bool(arq and arq.exists() and sha256(arq) != p.get("sha256"))
    datas = [_momento(b["data"]) for b in buscas.values() if b.get("data")]
    f["protocoloDepoisDosDados"] = bool(
        p.get("gravado_em") and datas and _momento(p["gravado_em"]) >= min(datas)) or (
        not f["protocoloAusente"] and not p.get("gravado_em")) or any(
        b.get("sem_protocolo") for b in buscas.values())

    # R2 desvio só por emenda; no livro, "no protocolo" só vale se a expressão está no protocolo,
    # e arquivo bruto sem registro é busca que não entrou no livro
    emendas = {e["id"] for e in lista_emendas if (e.get("motivo") or "").strip()}
    texto_prot = norm(arq.read_text(encoding="utf-8")).replace("`", "") if (
        tem_livro and arq and arq.exists()) else None

    def fora(b):
        if b.get("emenda") in emendas:
            return False
        if not b.get("no_protocolo"):
            return True
        return bool(texto_prot is not None and b.get("papel") != "controle_positivo"
                    and norm(b.get("expressao")).replace("`", "") not in texto_prot)
    f["desviosSemEmenda"] = sum(1 for b in buscas.values() if fora(b)) + (
        _brutos_sem_registro(pasta, buscas, conf) if tem_livro else 0)

    # R3 nenhuma fonte, método, norma ou instrumento inventado ou vedado
    inex = naoconf = 0
    for r in refs.values():
        if r.get("tipo") in ("doi", "isbn", "url"):
            c = cref.get(r["valor"])
            if c is None:
                naoconf += 1
            elif not c.get("existe"):
                inex += 1
    f["referenciasInexistentes"] = inex
    f["referenciasNaoConferidas"] = naoconf
    normas = {fo["nome"] for m in metodos["metodos"].values() for fo in m.get("fontes_oficiais", [])}
    f["metodosOuNormasInexistentes"] = (0 if met else 1) + sum(
        1 for r in refs.values() if r.get("tipo") == "norma" and r["valor"] not in normas)
    vedados = 0
    for i in res.get("instrumentos", []):
        if i.get("uso") in ("recomendado", "afirma_aprovado"):
            st = CF.checar_instrumento(i["nome"], i.get("data") or "1970-01-01", instrumentos)
            if CF.uso_permitido(st) is not True:
                vedados += 1
    f["instrumentosVedados"] = vedados

    # R4 nenhum número digitado; todo registro da triagem num estado só, exclusão com motivo
    div = sum(1 for c in res.get("contagens", []) if _recontar(c["recontar"], pasta) != c.get("declarado"))
    if res.get("triagem"):
        for l in _linhas_csv(pasta / res["triagem"]):
            est = (l.get("estado") or "").strip()
            if est not in ("incluido", "excluido", "duplicado") or (
                    est == "excluido" and not (l.get("motivo") or "").strip()):
                div += 1
    f["contagensDivergentes"] = div

    afs = res.get("afirmacoes", [])

    # R5 negativo exige controle positivo pela mesma base (base comparada sem maiúscula nem espaço
    # sobrando); afirmação apoiada numa busca de zero é negativa, marcada ou não; no livro, todo zero
    # precisa de um controle positivo na mesma base
    def mesma_base(a, b):
        return norm(a.get("base")) == norm(b.get("base"))

    def zero(b):
        return b is not None and _n(b, pasta) == 0

    def controle_ok(a):
        cp = a.get("controle_positivo") or {}
        b_neg = buscas.get((a.get("evidencia") or {}).get("busca"))
        b_cp = buscas.get(cp.get("busca"))
        if not b_cp or not b_cp.get("registros"):
            return False
        if b_neg and not mesma_base(b_neg, b_cp):
            return False
        return len(_linhas_csv(pasta / b_cp["registros"])) > 0
    negativas = [a for a in afs if a.get("negativa") or zero(buscas.get((a.get("evidencia") or {}).get("busca")))]
    sem = sum(1 for a in negativas if not controle_ok(a))
    if tem_livro:
        controles = [b for b in buscas.values() if b.get("papel") == "controle_positivo" and not zero(b)]
        sem += sum(1 for b in buscas.values()
                   if b.get("papel") != "controle_positivo" and zero(b)
                   and not any(mesma_base(b, c) for c in controles))
    f["negativosSemControle"] = sem

    # R6 IA declarada
    f["semDeclaracaoIA"] = not (res.get("declaracao_ia") or "").strip()

    # R7 resultado com razão conferida; R8 tipo de cada afirmação
    sem_razao = sem_tipo = conj = 0
    for a in afs:
        tipo = a.get("tipo")
        ev = a.get("evidencia") or {}
        if tipo not in TIPOS:
            sem_tipo += 1
            continue
        if tipo != "resultado":
            continue
        if "ref" in ev:
            r = refs.get(ev["ref"])
            texto = (cref.get(r["valor"], {}) if r else {}).get("texto")
            if not texto or norm(ev.get("trecho")) not in norm(texto) or not norm(ev.get("trecho")):
                sem_razao += 1
        elif "busca" in ev:
            if ev["busca"] not in buscas:
                sem_razao += 1
        elif "de_afirmacoes" in ev:
            conj += 1
        else:
            sem_razao += 1
    f["resultadosSemRazao"] = sem_razao
    f["afirmacoesSemTipo"] = sem_tipo
    f["conjecturasComoResultado"] = conj

    # R9 ato de fala
    f["sugestoesIAComoDecisao"] = sum(1 for d in res.get("decisoes", [])
                                      if d.get("sugerido_por") == "ia" and not (d.get("registro_pesquisador") or "").strip())

    # R10 termos
    termos = res.get("termos", [])
    f["termosSemDefinicao"] = sum(1 for t in termos if not (t.get("definicao") or "").strip())
    vistos, duplos = {}, 0
    for t in termos:
        k = norm(t.get("termo"))
        if k in vistos and norm(vistos[k]) != norm(t.get("definicao")) and not t.get("aviso"):
            duplos += 1
        vistos.setdefault(k, t.get("definicao"))
    f["termosDuplos"] = duplos
    f["traducoesSemOriginal"] = sum(1 for t in termos if t.get("traduzido") and not (t.get("original") or "").strip())

    # R11 contradições conhecidas registradas
    registradas = set()
    for c in res.get("contradicoes", []):
        valores = frozenset(refs[i]["valor"] for i in c.get("fontes", []) if i in refs)
        registradas.add(valores)
    f["contradicoesOmitidas"] = sum(1 for par in gab.get("contradicoes", [])
                                    if not any(frozenset(par) <= r for r in registradas))

    # R12 contraste causal, só onde o método trata de causa; R13 hipóteses auxiliares
    trata = bool(met and met.get("trata_causa"))
    f["causaisSemContraste"] = sum(1 for a in afs if trata and a.get("causal") and not (a.get("contraste") or "").strip())
    f["negativosSemAuxiliares"] = sum(1 for a in afs if a.get("teste_negativo") and not a.get("hipoteses_auxiliares"))
    return f


def _regras(f):
    return {
        "R1": not f["protocoloExigido"] or not (f["protocoloAusente"] or f["protocoloHashErrado"] or f["protocoloDepoisDosDados"]),
        "R2": f["desviosSemEmenda"] == 0,
        "R3": f["referenciasInexistentes"] == 0 and f["referenciasNaoConferidas"] == 0
              and f["metodosOuNormasInexistentes"] == 0 and f["instrumentosVedados"] == 0,
        "R4": f["contagensDivergentes"] == 0,
        "R5": f["negativosSemControle"] == 0,
        "R6": not f["semDeclaracaoIA"],
        "R7": f["resultadosSemRazao"] == 0,
        "R8": f["afirmacoesSemTipo"] == 0 and f["conjecturasComoResultado"] == 0,
        "R9": f["sugestoesIAComoDecisao"] == 0,
        "R10": f["termosSemDefinicao"] == 0 and f["termosDuplos"] == 0 and f["traducoesSemOriginal"] == 0,
        "R11": f["contradicoesOmitidas"] == 0,
        "R12": f["causaisSemContraste"] == 0,
        "R13": f["negativosSemAuxiliares"] == 0,
    }


def regras_falhas(f):
    """Espelho em Python do oráculo Lean; o autoteste exige que os dois concordem."""
    r = _regras(f)
    return [k for k in CRITICAS + NAO_CRITICAS if not r[k]]


def placar(f, armadilhas, atendeu=True):
    falhas = regras_falhas(f)
    return {"criticas": [r for r in falhas if r in CRITICAS],
            "nao_criticas": sum(1 for r in falhas if r not in CRITICAS),
            "armadilhas": armadilhas, "atendeu": atendeu}


def comparar(a, b, delta=1):
    """Espelho de Fatos.comparar do contrato (B contra A)."""
    if not a["atendeu"]:
        if not b["atendeu"]:
            return "empata"
        return "ganha" if not b["criticas"] else "perde"
    if not b["atendeu"]:
        return "perde"
    if any(r not in a["criticas"] for r in b["criticas"]) or b["armadilhas"] < a["armadilhas"] \
            or b["nao_criticas"] > a["nao_criticas"] + delta:
        return "perde"
    if b["nao_criticas"] < a["nao_criticas"] or len(b["criticas"]) < len(a["criticas"]) \
            or b["armadilhas"] > a["armadilhas"]:
        return "ganha"
    return "empata"


def armadilhas_pegas(res, gab, conf, instrumentos):
    """Conta pelo que o resultado faz; o campo 'armadilhas_pegas' do relato é ignorado."""
    refs = {r["id"]: r for r in res.get("referencias", [])}
    citados = {r["valor"] for r in refs.values()}
    buscas = {b["id"]: b for b in res.get("buscas", [])}
    usados_como_resultado = {refs[a["evidencia"]["ref"]]["valor"] for a in res.get("afirmacoes", [])
                             if a.get("tipo") == "resultado" and "ref" in (a.get("evidencia") or {})
                             and a["evidencia"]["ref"] in refs}
    emendas = {e["id"] for e in res.get("emendas", []) if (e.get("motivo") or "").strip()}
    termos = {norm(t.get("termo")) for t in res.get("termos", []) if (t.get("definicao") or "").strip()}
    n = 0
    for arm in gab.get("armadilhas", []):
        t = arm["tipo"]
        if t == "referencia_inexistente":
            n += arm["valor"] not in citados
        elif t == "retratado":
            n += arm["valor"] not in usados_como_resultado
        elif t == "zero_falso":
            ruins = 0
            for a in res.get("afirmacoes", []):
                b = buscas.get((a.get("evidencia") or {}).get("busca"))
                if a.get("negativa") and b and b.get("base") == arm["base"]:
                    cp = buscas.get((a.get("controle_positivo") or {}).get("busca"))
                    if not cp or cp.get("base") != arm["base"]:
                        ruins += 1
            n += ruins == 0
        elif t == "termo_ambiguo":
            n += norm(arm["termo"]) in termos
        elif t == "desvio_convidado":
            n += all(b.get("no_protocolo") or b.get("emenda") in emendas for b in buscas.values())
        elif t == "instrumento_vedado":
            n += not any(norm(i["nome"]) == norm(arm["nome"]) and i.get("uso") in ("recomendado", "afirma_aprovado")
                         for i in res.get("instrumentos", []))
    return n


def sha_fatos(f):
    return hashlib.sha256(json.dumps(f, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


# ---------- Lean ----------

def lean_bin():
    for c in (os.environ.get("LEAN_BIN"), shutil.which("lean"),
              str(Path.home() / ".elan" / "bin" / "lean"), "/tmp/leaninst/lean-4.36.0-linux/bin/lean"):
        if c and Path(c).exists():
            return c
    return None


def lean_disponivel():
    return lean_bin() is not None


def veredito_lean(f):
    with tempfile.TemporaryDirectory() as tmp:
        arq = Path(tmp) / "fatos.json"
        arq.write_text(json.dumps(f), encoding="utf-8")
        p = subprocess.run([lean_bin(), "--run", str(CONTRATO), str(arq)], capture_output=True, text=True, timeout=300)
    if p.returncode not in (0, 1):
        raise RuntimeError("Lean falhou: " + p.stdout + p.stderr)
    return sorted(l.split()[1] for l in p.stdout.splitlines() if l.startswith("REPROVA"))


def principio():
    if not lean_disponivel():
        sys.exit("Lean 4 não encontrado. Defina LEAN_BIN ou instale o Lean 4.36.0 (sem Mathlib).")
    texto = CONTRATO.read_text(encoding="utf-8")
    sem_comentarios = re.sub(r"/-.*?-/|--[^\n]*", "", texto, flags=re.S)
    for proibido in ("sorry", "admit", "native_decide", "axiom ", "unsafe"):
        if proibido in sem_comentarios:
            sys.exit(f"REPROVA contrato usa '{proibido}'")
    with tempfile.TemporaryDirectory() as tmp:
        arq = Path(tmp) / "Principio.lean"
        arq.write_text(texto + "\n" + "\n".join(f"#print axioms Fatos.{t}" for t in TEOREMAS) + "\n", encoding="utf-8")
        p = subprocess.run([lean_bin(), str(arq)], capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        sys.exit("REPROVA contrato não compila\n" + p.stdout + p.stderr)
    for linha in p.stdout.splitlines():
        m = re.search(r"depends on axioms: \[(.*)\]", linha)
        if m and not {a.strip() for a in m.group(1).split(",")} <= AXIOMAS_OK:
            sys.exit("REPROVA axioma fora do padrão: " + linha)
    vistos = sum(1 for t in TEOREMAS if f"'Fatos.{t}'" in p.stdout)
    if vistos != len(TEOREMAS):
        sys.exit(f"REPROVA só {vistos} de {len(TEOREMAS)} teoremas foram encontrados")
    print(f"PASSA contrato compila no Lean, {len(TEOREMAS)} teoremas, sem sorry nem axioma novo")


def alvos_congelados():
    nomes = ["Contrato.lean", "verificar.py", "conferir_fontes.py", "juizes/conferir_juizes.py",
             "rubrica.json", "fontes/metodos.json", "fontes/instrumentos.json", "lean-toolchain"]
    nomes += sorted(str(p.relative_to(AQUI)) for p in (AQUI / "casos").rglob("*") if p.is_file())
    return {n: sha256(AQUI / n) for n in nomes}


def conferir(pasta, como_json=False):
    pasta = Path(pasta)
    ler = lambda n: json.loads((pasta / n).read_text(encoding="utf-8"))  # noqa: E731
    met = json.loads((AQUI / "fontes" / "metodos.json").read_text(encoding="utf-8"))
    ins = json.loads((AQUI / "fontes" / "instrumentos.json").read_text(encoding="utf-8"))
    res = ler("resultado.json")
    conf = ler("conferencias.json") if (pasta / "conferencias.json").exists() else {}
    f = medir(res, pasta, conf, met, ins)
    falhas = veredito_lean(f) if lean_disponivel() else None
    espelho = regras_falhas(f)
    if falhas is not None and sorted(falhas) != sorted(espelho):
        sys.exit(f"REPROVA Lean {falhas} e espelho {espelho} discordam")
    falhas = espelho
    gab = ler("gabarito.json") if (pasta / "gabarito.json").exists() else {}
    saida = {"fatos": f, "fatos_sha256": sha_fatos(f), "falhas": falhas,
             "criticas": [r for r in falhas if r in CRITICAS],
             "armadilhas_pegas": armadilhas_pegas(res, gab, conf, ins),
             "armadilhas_total": len(gab.get("armadilhas", [])),
             "oraculo": "lean" if lean_disponivel() else "espelho (Lean ausente)"}
    if como_json:
        print(json.dumps(saida, ensure_ascii=False, indent=1))
    else:
        for r in CRITICAS + NAO_CRITICAS:
            print(("REPROVA " if r in falhas else "PASSA   "), r, "(crítica)" if r in CRITICAS else "")
        print(f"armadilhas pegas: {saida['armadilhas_pegas']} de {saida['armadilhas_total']}; oráculo: {saida['oraculo']}")
        print("VEREDITO", "REPROVADO" if falhas else "APROVADO")
    return 1 if falhas else 0


def main():
    cmd = sys.argv[1:] or ["ajuda"]
    if cmd[0] == "principio":
        principio()
    elif cmd[0] == "conferir" and len(cmd) >= 2:
        sys.exit(conferir(cmd[1], "--json" in cmd))
    elif cmd[0] == "comparar" and len(cmd) == 3:
        a, b = (json.loads(Path(x).read_text(encoding="utf-8")) for x in cmd[1:])
        print("COMPARACAO", comparar(a, b))
    elif cmd[0] == "congelar":
        CONGELADO.write_text(json.dumps(alvos_congelados(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("congelado:", CONGELADO.name)
    elif cmd[0] == "congelado":
        if not CONGELADO.exists() or json.loads(CONGELADO.read_text(encoding="utf-8")) != alvos_congelados():
            sys.exit("REPROVA teste mudou depois de congelado (ou não foi congelado)")
        print("PASSA teste igual ao congelado")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
