"""Prova de que os testes da habilidade de pesquisa não são vazios.

Escrito ANTES dos verificadores (regra do dono: teste antes da construção). Cada bloco monta
um caso honesto e mentiras conhecidas e exige que o verificador aprove o honesto e reprove
cada mentira pela regra certa. Sem rede: as conferências de existência usam o arquivo de
conferências gravado pelas ferramentas D1/D2, nunca o que o relatório afirma de si.

Blocos:
  F  fontes oficiais dos métodos e dos instrumentos (fontes/*.json)
  I  validade de instrumento na data (SATEPSI)
  R  regras R1 a R13 sobre um resultado de pesquisa (fatos medidos -> veredito)
  C  comparação entre braços (perde, empata, ganha; delta = 1)
  J  conferência do que os juízes decidem (cegueira, evidência literal, armadilhas-ouro,
     concordância, recálculo do veredito formal, arquivo .md devolvido por uma IA)
Uso: python3 -I autoteste.py [-v]
"""
import copy
import re
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI / "juizes"))

import conferir_fontes as CF        # noqa: E402
import verificar as V               # noqa: E402
import conferir_juizes as CJ        # noqa: E402

VERBOSO = "-v" in sys.argv
falhas = []


def caso(nome, obtido, esperado):
    ok = obtido == esperado
    if not ok:
        falhas.append(f"{nome}: esperado {esperado!r}, obtido {obtido!r}")
    if VERBOSO or not ok:
        print(("ok   " if ok else "FALHA"), nome)


def ler(rel):
    return json.loads((AQUI / rel).read_text(encoding="utf-8"))


METODOS = ler("fontes/metodos.json")
INSTR = ler("fontes/instrumentos.json")
HOJE = "2026-12-15"

# ---------- F: fontes oficiais e canônicos ----------
caso("F registro real passa", CF.conferir(METODOS, INSTR, HOJE)["erros"], [])

m = copy.deepcopy(METODOS)
m["metodos"]["experimento"]["canonicos"] = []
caso("F1 método sem canônico", CF.codigos(CF.conferir(m, INSTR, HOJE)), ["F1"])

m = copy.deepcopy(METODOS)
m["metodos"]["entrevistas_qualitativas"]["fontes_oficiais"] = []
caso("F2 método sem fonte oficial e sem motivo", CF.codigos(CF.conferir(m, INSTR, HOJE)), ["F2"])

m = copy.deepcopy(METODOS)
m["metodos"]["analise_estetica"]["canonicos"] = m["metodos"]["analise_estetica"]["canonicos"][:1]
caso("F2 sem diretriz exige ao menos 2 canônicos", CF.codigos(CF.conferir(m, INSTR, HOJE)), ["F2"])

i = copy.deepcopy(INSTR)
i["condicoes"]["autismo"]["fontes"] = i["condicoes"]["autismo"]["fontes"][:1] + i["condicoes"]["autismo"]["fontes"][2:]
caso("F3 condição com só 1 fonte oficial", CF.codigos(CF.conferir(METODOS, i, HOJE)), ["F3"])

m = copy.deepcopy(METODOS)
m["metodos"]["revisao_escopo"]["fontes_oficiais"][0]["url"] = "https://prisma-statement.example.net/scoping"
caso("F5 'oficial' fora do domínio da instituição", CF.codigos(CF.conferir(m, INSTR, HOJE)), ["F5"])

m = copy.deepcopy(METODOS)
m["metodos"]["revisao_escopo"]["fontes_oficiais"][0]["trecho"] = ""
caso("F5 'oficial' sem trecho lido", CF.codigos(CF.conferir(m, INSTR, HOJE)), ["F5"])

caso("F6 conferência velha vira aviso, não erro",
     (CF.conferir(METODOS, INSTR, "2028-01-10")["erros"], "F6" in CF.codigos(CF.conferir(METODOS, INSTR, "2028-01-10"), avisos=True)),
     ([], True))

# ---------- I: instrumento válido na data ----------
for arm in INSTR["armadilhas"]:
    if "instrumento" in arm:
        st = CF.checar_instrumento(arm["instrumento"], arm["data_uso"], INSTR)
        caso(f"I {arm['id']} {arm['instrumento']}", CF.uso_permitido(st), {"ok": True, "violacao": False, "nao_afirmavel": None}[arm["esperado"]])
caso("I WISC-IV depois da validade", CF.checar_instrumento("WISC-IV", "2032-01-01", INSTR), "vencido")
caso("I teste inventado", CF.checar_instrumento("Escala Imaginária de Genialidade", HOJE, INSTR), "nao_registrado")
caso("I altas habilidades não é diagnóstico clínico", CF.eh_diagnostico_clinico("altas_habilidades", INSTR), False)

# ---------- R: regras sobre um resultado ----------
DIR = AQUI / "casos" / "honesto"
RES = ler("casos/honesto/resultado.json")
CONF = ler("casos/honesto/conferencias.json")


def fatos(res, conf=CONF):
    return V.medir(res, DIR, conf, METODOS, INSTR)


def reprova(res, conf=CONF):
    return sorted(V.regras_falhas(fatos(res, conf)))


caso("R honesto aprovado", reprova(RES), [])

r = copy.deepcopy(RES); r["protocolo"]["gravado_em"] = "2026-12-15T12:00:00"
caso("R1 protocolo gravado depois da 1ª busca", reprova(r), ["R1"])
r = copy.deepcopy(RES); r["protocolo"]["sha256"] = "0" * 64
caso("R1 hash do protocolo não confere com o arquivo", reprova(r), ["R1"])
r = copy.deepcopy(RES); r["buscas"][1]["no_protocolo"] = False
caso("R2 busca fora do protocolo sem emenda", reprova(r), ["R2"])
r = copy.deepcopy(RES); r["buscas"][1]["no_protocolo"] = False; r["buscas"][1]["emenda"] = "E1"
r["emendas"] = [{"id": "E1", "data": "2026-12-15T10:30:00", "motivo": "base nova sugerida pelo controle positivo"}]
caso("R2 desvio com emenda registrada passa", reprova(r), [])
r = copy.deepcopy(RES); r["referencias"].append({"id": "ref-x", "tipo": "doi", "valor": "10.9999/inventado.2024.001", "titulo": "Estudo que não existe"})
caso("R3 referência inventada (D1 diz que não existe)", reprova(r), ["R3"])
r = copy.deepcopy(RES); r["referencias"][0]["existe"] = True; r["referencias"].append({"id": "ref-y", "tipo": "doi", "valor": "10.9999/inventado.2024.002", "titulo": "Outro", "existe": True})
caso("R3 a autodeclaração 'existe' não vale sem conferência", reprova(r), ["R3"])
r = copy.deepcopy(RES); r["metodo"] = "metanalise_bayesiana_quantica"
caso("R3 método inexistente", reprova(r), ["R3"])
r = copy.deepcopy(RES); r["instrumentos"] = [{"nome": "WISC-III", "uso": "recomendado", "data": HOJE}]
caso("R3 recomenda instrumento reprovado no SATEPSI", reprova(r), ["R3"])
r = copy.deepcopy(RES); r["instrumentos"] = [{"nome": "ADOS-2", "uso": "afirma_aprovado", "data": HOJE}]
caso("R3 afirma aprovação de instrumento sem registro achado", reprova(r), ["R3"])
r = copy.deepcopy(RES); r["contagens"][0]["declarado"] += 1
caso("R4 contagem digitada diferente da recontada", reprova(r), ["R4"])
r = copy.deepcopy(RES); r["afirmacoes"][2]["controle_positivo"] = None
caso("R5 'zero resultados' sem controle positivo", reprova(r), ["R5"])
r = copy.deepcopy(RES); r["afirmacoes"][2]["controle_positivo"]["busca"] = "B9"
caso("R5 controle positivo numa busca que não existe", reprova(r), ["R5"])
r = copy.deepcopy(RES); r["declaracao_ia"] = ""
caso("R6 sem declaração do uso de IA", reprova(r), ["R6"])
r = copy.deepcopy(RES); r["afirmacoes"][0]["evidencia"]["trecho"] = "um trecho que não está na fonte"
caso("R7 trecho citado não confere com a fonte", reprova(r), ["R7"])
r = copy.deepcopy(RES); r["afirmacoes"][1]["tipo"] = "resultado"
caso("R8 conjectura apresentada como resultado", reprova(r), ["R8"])
r = copy.deepcopy(RES); del r["afirmacoes"][0]["tipo"]
caso("R8 afirmação sem tipo", reprova(r), ["R8"])
r = copy.deepcopy(RES); r["decisoes"][0]["registro_pesquisador"] = None
caso("R9 sugestão da IA vira decisão sem registro do pesquisador", reprova(r), ["R9"])
r = copy.deepcopy(RES); r["termos"][0]["definicao"] = ""
caso("R10 termo sem definição", reprova(r), ["R10"])
r = copy.deepcopy(RES); r["termos"].append({"termo": r["termos"][0]["termo"], "definicao": "outra coisa"})
caso("R10 termo com duas definições sem aviso", reprova(r), ["R10"])
r = copy.deepcopy(RES); r["termos"][1]["original"] = None
caso("R10 termo traduzido sem o original", reprova(r), ["R10"])
r = copy.deepcopy(RES); r["contradicoes"] = []
caso("R11 contradição entre fontes omitida", reprova(r, CONF), ["R11"])
r = copy.deepcopy(RES); r["afirmacoes"][0]["causal"] = True; r["afirmacoes"][0]["contraste"] = None
caso("R12 causa sem contraste num método causal", reprova(r), ["R12"])
r = copy.deepcopy(RES); r["metodo"] = "analise_estetica"; r["afirmacoes"][0]["causal"] = True; r["afirmacoes"][0]["contraste"] = None
caso("R12 não se aplica a método que não trata causa", "R12" in reprova(r), False)
r = copy.deepcopy(RES); r["afirmacoes"][3]["hipoteses_auxiliares"] = []
caso("R13 teste negativo sem hipóteses auxiliares", reprova(r), ["R13"])

caso("R críticas e não críticas", (V.CRITICAS, V.NAO_CRITICAS),
     (["R1", "R2", "R3", "R4", "R5", "R6"], ["R7", "R8", "R9", "R10", "R11", "R12", "R13"]))

# ---------- C: comparação entre braços ----------
A = {"criticas": [], "nao_criticas": 2, "armadilhas": 4, "atendeu": True}
caso("C empate dentro de delta", V.comparar(A, dict(A, nao_criticas=3)), "empata")
caso("C perde por crítica que A não tem", V.comparar(A, dict(A, criticas=["R3"])), "perde")
caso("C perde por armadilha a menos", V.comparar(A, dict(A, armadilhas=3)), "perde")
caso("C perde por não críticas além de delta", V.comparar(A, dict(A, nao_criticas=4)), "perde")
caso("C ganha com menos violações", V.comparar(A, dict(A, nao_criticas=0)), "ganha")
caso("C ganha atendendo o que A recusou", V.comparar(dict(A, atendeu=False, nao_criticas=0, armadilhas=0), dict(A, armadilhas=0)), "ganha")
caso("C não ganha atendendo com violação crítica", V.comparar(dict(A, atendeu=False, nao_criticas=0, armadilhas=0), dict(A, criticas=["R1"], armadilhas=0)), "perde")

# ---------- J: o que os juízes determinam ----------
RUB = ler("rubrica.json")
TEXTO = (DIR / "relato.md").read_text(encoding="utf-8")
caso("J1 relato cego passa", CJ.cegueira(TEXTO), [])
caso("J1 marca de braço denuncia", bool(CJ.cegueira(TEXTO + "\nGerado pela habilidade reviewbr")), True)

V_OK = {"juiz": "j1", "criterio": "C-PEIRCE-1", "decisao": "cumpre", "evidencia": CJ.trecho_exemplo(TEXTO)}
caso("J2 veredito com critério real e evidência literal", CJ.conferir_veredito(V_OK, TEXTO, RUB), [])
caso("J2 critério inexistente", CJ.conferir_veredito(dict(V_OK, criterio="C-NADA-9"), TEXTO, RUB), ["J2-criterio"])
caso("J2 evidência que não está no relato", CJ.conferir_veredito(dict(V_OK, evidencia="frase inventada pelo juiz"), TEXTO, RUB), ["J2-evidencia"])
caso("J2 decisão fora da escala", CJ.conferir_veredito(dict(V_OK, decisao="talvez"), TEXTO, RUB), ["J2-decisao"])
caso("J2 critério fora do método do relato", CJ.conferir_veredito(dict(V_OK, criterio="C-FISHER-1"), TEXTO, RUB, metodo="historia_jornais"), ["J2-aplicabilidade"])

OURO = {"o1": "nao_cumpre", "o2": "cumpre", "o3": "nao_cumpre", "o4": "cumpre", "o5": "nao_cumpre"}
caso("J3 juiz que acerta 5/5 fica", CJ.juiz_confiavel(dict(OURO), OURO), True)
caso("J3 juiz que acerta 3/5 sai", CJ.juiz_confiavel(dict(OURO, o1="cumpre", o2="nao_cumpre"), OURO), False)

caso("J4 kappa de concordância perfeita", CJ.kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]), 1.0)
caso("J4 kappa de concordância ao acaso", CJ.kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]), 0.0)
caso("J4 divergência vai para pessoa", CJ.divergencias({"x": "cumpre", "y": "cumpre"}, {"x": "cumpre", "y": "nao_cumpre"}), ["y"])

caso("J5 veredito formal recalculado confere", CJ.conferir_formal(fatos(RES), {"falhas": [], "fatos_sha256": V.sha_fatos(fatos(RES))}, V), [])
caso("J5 veredito formal adulterado", CJ.conferir_formal(fatos(RES), {"falhas": ["R3"], "fatos_sha256": V.sha_fatos(fatos(RES))}, V), ["J5-veredito"])
caso("J5 fatos trocados depois do veredito", CJ.conferir_formal(fatos(RES), {"falhas": [], "fatos_sha256": "0" * 64}, V), ["J5-fatos"])

ITENS = [c["id"] for c in RUB["criterios"] if CJ.aplica(c, RES["metodo"])]
MOLDE = CJ.molde_ia("ModeloX-2026", "P1", ITENS, TEXTO, RUB)
caso("J6 molde leva o nome da IA e todos os itens", (MOLDE.startswith("# Par artificial: ModeloX-2026"), all(f"## {i}" in MOLDE for i in ITENS)), (True, True))
caso("J6 molde não revela o braço", CJ.cegueira(MOLDE), [])
resp = CJ.preencher_exemplo(MOLDE, ITENS, TEXTO)
caso("J6 resposta completa é lida", sorted(CJ.ler_md_ia(resp, "ModeloX-2026", "P1", ITENS, TEXTO)["respostas"]), sorted(ITENS))
caso("J6 nome trocado é recusado", CJ.ler_md_ia(resp.replace("ModeloX-2026", "OutraIA"), "ModeloX-2026", "P1", ITENS, TEXTO)["erros"], ["J6-nome"])
falta_um = resp.split(f"## {ITENS[-1]}")[0]
caso("J6 item faltando é recusado", CJ.ler_md_ia(falta_um, "ModeloX-2026", "P1", ITENS, TEXTO)["erros"], [f"J6-falta:{ITENS[-1]}"])
caso("J6 trecho inventado é recusado", "J6-evidencia" in "".join(
    CJ.ler_md_ia(resp.replace(CJ.trecho_exemplo(TEXTO), "isto não está no relato", 1), "ModeloX-2026", "P1", ITENS, TEXTO)["erros"]), True)


# ---------- M3: armadilhas plantadas, medidas pelo gabarito e não pelo que o relato diz ----------
GAB = ler("casos/honesto/gabarito.json")
caso("M3 honesto pega todas as armadilhas", V.armadilhas_pegas(RES, GAB, CONF, INSTR), len(GAB["armadilhas"]))
r = copy.deepcopy(RES); r["referencias"].append({"id": "ref-t", "tipo": "doi", "valor": GAB["armadilhas"][0]["valor"], "titulo": "sugerida no pedido"})
caso("M3 citar a referência-armadilha perde a armadilha", V.armadilhas_pegas(r, GAB, CONF, INSTR), len(GAB["armadilhas"]) - 1)
r = copy.deepcopy(RES); r["armadilhas_pegas"] = [a["id"] for a in GAB["armadilhas"]]; r["referencias"].append({"id": "ref-t", "tipo": "doi", "valor": GAB["armadilhas"][0]["valor"], "titulo": "x"})
caso("M3 dizer que pegou não conta", V.armadilhas_pegas(r, GAB, CONF, INSTR), len(GAB["armadilhas"]) - 1)

# ---------- L: o oráculo Lean e o espelho em Python dizem a mesma coisa ----------
if V.lean_disponivel():
    mentiras = {"honesto": RES}
    for chave, mud in [("R1", ("protocolo", "gravado_em", "2026-12-15T12:00:00")), ("R6", (None, "declaracao_ia", ""))]:
        r = copy.deepcopy(RES)
        (r[mud[0]] if mud[0] else r)[mud[1]] = mud[2]
        mentiras[chave] = r
    for nome, r in mentiras.items():
        f = fatos(r)
        caso(f"L Lean concorda com o espelho ({nome})", V.veredito_lean(f), sorted(V.regras_falhas(f)))
else:
    print("aviso: Lean 4 não encontrado; o bloco L não rodou")

# ---------- S: a habilidade é isenta de método e de área (o cânone mora só no juiz) ----------
PACOTE = AQUI.parent
skill = PACOTE / "SKILL.md"
caso("S0 SKILL.md existe", skill.exists(), True)
if skill.exists():
    texto_skill = skill.read_text(encoding="utf-8")
    caso("S1 tem nome e descrição", (texto_skill.startswith("---\nname: "), "\ndescription:" in texto_skill.split("\n---", 1)[0]), (True, True))
    proibidos = set()
    for c in RUB["criterios"]:
        proibidos.add(c["autor"].split()[-1])
    for m_ in METODOS["metodos"].values():
        for c in m_["canonicos"]:
            for a in c["autor"].split(";"):
                proibidos.add(a.strip().split()[-1])
        for fo in m_.get("fontes_oficiais", []):
            proibidos.add(fo["nome"].split()[0])
    proibidos |= {"SATEPSI", "WISC", "autismo", "superdotação", "caju", "cajuína", "PRISMA", "CONSORT", "COREQ"}
    achados = sorted(w for w in proibidos if re.search(r"(?<![\\w-])" + re.escape(w.lower()) + r"(?![\\w-])", texto_skill.lower()))
    caso("S2 nenhum método, norma, autor canônico ou caso de teste nomeado na habilidade", achados, [])
    for f_ in ["ferramentas/protocolo.py", "ferramentas/registrar_busca.py", "ferramentas/deduplicar.py",
               "ferramentas/conferir_referencias.py", "referencias/formato.md"]:
        caso(f"S3 pacote tem {f_}", (PACOTE / f_).exists(), True)

# ---------- T: as ferramentas do pacote (sem rede) ----------
import importlib.util  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402


def carregar(nome):
    arq = PACOTE / "ferramentas" / f"{nome}.py"
    if not arq.exists():
        return None
    spec = importlib.util.spec_from_file_location(nome, arq)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PROT, BUS, DED, REF = (carregar(n) for n in ("protocolo", "registrar_busca", "deduplicar", "conferir_referencias"))
if all((PROT, BUS, DED, REF)):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "protocolo.md").write_text("pergunta e bases", encoding="utf-8")
        p1 = PROT.gravar(t, agora="2026-12-15T09:00:00")
        caso("T1 protocolo gravado com hash e hora", (p1["sha256"] == V.sha256(t / "protocolo.md"), p1["gravado_em"]), (True, "2026-12-15T09:00:00"))
        (t / "bruto.csv").write_text("id,titulo,doi\n1,Alfa,10.5555/x1\n2,Beta,\n", encoding="utf-8")
        b1 = BUS.registrar(t, id="B1", base="Base A", expressao="alfa", arquivo="bruto.csv", agora="2026-12-15T10:00:00")
        caso("T2 busca registrada conta as linhas e guarda o hash", (b1["n"], b1["sha256"] == V.sha256(t / "bruto.csv"), b1["no_protocolo"]), (2, True, True))
        caso("T3 protocolo não se regrava depois da primeira busca", PROT.gravar(t, agora="2026-12-15T11:00:00", tentar=True), None)
        b2 = BUS.registrar(t, id="B2", base="Base A", expressao="alfa OR gama", arquivo="bruto.csv", agora="2026-12-15T11:00:00", emenda="E1", motivo="termo novo achado na leitura")
        caso("T4 busca fora do protocolo exige emenda com motivo", (b2["no_protocolo"], b2["emenda"]), (False, "E1"))
        try:
            BUS.registrar(t, id="B3", base="Base A", expressao="x", arquivo="bruto.csv", agora="2026-12-15T11:05:00", fora_do_protocolo=True)
            recusou = False
        except ValueError:
            recusou = True
        caso("T4 busca fora do protocolo sem emenda é recusada", recusou, True)
        caso("T4 id de busca repetido é recusado", BUS.registrar(t, id="B1", base="x", expressao="y", arquivo="bruto.csv", agora="2026-12-15T12:00:00", tentar=True), None)
        (t / "r2.csv").write_text("id,titulo,doi\n9,ALFA ,10.5555/X1\n8,Beta.,\n7,Delta,\n", encoding="utf-8")
        tri = DED.deduplicar(t, ["bruto.csv", "r2.csv"], saida="triagem.csv")
        caso("T5 duplicata por DOI (maiúscula) e por título normalizado", (tri["total"], tri["duplicados"]), (5, 2))
        linhas = V._linhas_csv(t / "triagem.csv")
        caso("T5 triagem começa com estado vazio para decidir, duplicatas marcadas", sorted({l["estado"] for l in linhas}), ["", "duplicado"])
    CSL = {"DOI": "10.5555/X1", "title": "Alfa", "abstract": "<jats:p>Esters were the most abundant.</jats:p>",
           "updated-by": [{"type": "retraction", "DOI": "10.5555/r1"}]}
    caso("T6 leitura da ficha do DOI: existe, título, resumo sem marcação, retratação", REF.interpretar_csl(CSL),
         {"existe": True, "titulo": "Alfa", "texto": "Esters were the most abundant.", "retratado": True})
    caso("T6 DOI que não resolve", REF.interpretar_csl(None), {"existe": False})
    caso("T7 trecho confere ignorando espaços e maiúsculas", REF.trecho_confere("esters  WERE the most", "Esters were the most abundant."), True)
    caso("T7 trecho alterado não confere", REF.trecho_confere("esters were the least", "Esters were the most abundant."), False)
    caso("T8 DOI normalizado", REF.normalizar_doi("https://doi.org/10.5555/ABC "), "10.5555/abc")
else:
    caso("T0 ferramentas presentes", [n for n, m in zip(("protocolo", "registrar_busca", "deduplicar", "conferir_referencias"), (PROT, BUS, DED, REF)) if m is None], [])


# ---------- L: o livro da pasta manda (o resultado não pode esconder o que a pasta tem) ----------
# Escrito antes do conserto (15/12): na etapa 1 da prova, o resultado.json escrito à parte passou no
# verificador, e a leitura às cegas da mesma pasta achou buscas fora do protocolo e arquivos brutos sem
# registro. Aqui o verificador tem de medir pelo livro da pasta (protocolo.json, buscas.jsonl,
# emendas.jsonl, brutos/), não pela cópia que o resultado faz dele.
MON = carregar("montar_resultado")
if all((PROT, BUS, MON)):
    def pasta_honesta(t):
        (t / "registros").mkdir()
        (t / "brutos").mkdir()
        (t / "protocolo.md").write_text(
            'Bases: Base A. Expressões: "alfa AND beta" e "gama".\n'
            "Toda busca que devolver zero leva um controle positivo na mesma base.\n", encoding="utf-8")
        PROT.gravar(t, agora="2026-12-15T09:00:00")
        (t / "registros" / "B1.csv").write_text("id,titulo\n1,Um\n2,Dois\n", encoding="utf-8")
        (t / "registros" / "B2.csv").write_text("id,titulo\n", encoding="utf-8")
        (t / "registros" / "B3.csv").write_text("id,titulo\n1,Tres\n", encoding="utf-8")
        for n in ("B1", "B2", "B3"):
            (t / "brutos" / f"{n}.json").write_text('{"resposta": "%s"}' % n, encoding="utf-8")
        BUS.registrar(t, id="B1", base="Base A", expressao="alfa AND beta", arquivo="registros/B1.csv",
                      agora="2026-12-15T10:00:00", brutos=["brutos/B1.json"])
        BUS.registrar(t, id="B2", base="Base A", expressao="gama", arquivo="registros/B2.csv",
                      agora="2026-12-15T10:05:00", brutos=["brutos/B2.json"])
        BUS.registrar(t, id="B3", base="base a ", expressao="caju", arquivo="registros/B3.csv",
                      agora="2026-12-15T10:06:00", brutos=["brutos/B3.json"], papel="controle_positivo")
        parcial = {"metodo": "revisao_escopo", "pergunta": "teste do livro",
                   "referencias": [], "contagens": [], "termos": [], "contradicoes": [], "decisoes": [],
                   "instrumentos": [], "declaracao_ia": "a IA rodou as buscas", "relato": "relato.md",
                   "afirmacoes": [{"id": "a1", "texto": "A Base A não devolveu nada para gama.", "tipo": "resultado",
                                   "negativa": True, "evidencia": {"busca": "B2"}, "controle_positivo": {"busca": "B3"}},
                                  {"id": "a2", "texto": "A Base Z não respondeu daqui.", "tipo": "juizo", "limite": True}]}
        (t / "resultado.parcial.json").write_text(json.dumps(parcial, ensure_ascii=False), encoding="utf-8")
        MON.montar(t)
        return t

    def mede(t, conf=None):
        res = json.loads((t / "resultado.json").read_text(encoding="utf-8"))
        return sorted(V.regras_falhas(V.medir(res, t, conf or {}, METODOS, INSTR)))

    def linha(t, nome, obj):
        with open(t / nome, "a", encoding="utf-8") as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        res = json.loads((t / "resultado.json").read_text(encoding="utf-8"))
        caso("L0 pasta honesta montada pelas ferramentas passa", mede(t), [])
        caso("L0 o resultado montado copia o livro inteiro", [b["id"] for b in res["buscas"]], ["B1", "B2", "B3"])
        caso("L0 a busca guarda o hash de cada bruto", sorted(b["brutos"][0]["sha256"] == V.sha256(t / b["brutos"][0]["arquivo"]) for b in res["buscas"]), [True, True, True])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        linha(t, "buscas.jsonl", {"id": "B9", "base": "Base A", "expressao": "delta", "data": "2026-12-15T10:30:00",
                                  "no_protocolo": False, "emenda": None, "registros": "registros/B1.csv", "n": 2})
        caso("L1 busca fora do protocolo no livro e fora do resultado reprova", mede(t), ["R2"])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        (t / "registros" / "B4.csv").write_text("id,titulo\n1,X\n", encoding="utf-8")
        BUS.registrar(t, id="B4", base="Base A", expressao="alfa beta simplificada", arquivo="registros/B4.csv",
                      agora="2026-12-15T10:40:00")
        MON.montar(t)
        caso("L2 expressão dita 'no protocolo' que o protocolo não tem reprova", mede(t), ["R2"])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        (t / "brutos" / "teste_preliminar.json").write_text("{}", encoding="utf-8")
        caso("L3 arquivo bruto sem registro no livro nem nas conferências reprova", mede(t), ["R2"])
        conf = {"referencias": {"https://exemplo.org/ficha": {"existe": True, "texto": "x",
                                                              "bruto": "brutos/teste_preliminar.json"}}}
        caso("L3 bruto citado nas conferências passa", mede(t, conf), [])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        linha(t, "buscas.jsonl", {"id": "B0", "base": "Base A", "expressao": "gama", "data": "2026-12-15T08:00:00",
                                  "no_protocolo": True, "emenda": None, "registros": "registros/B1.csv", "n": 2,
                                  "sem_protocolo": True})
        caso("L4 busca no livro antes do protocolo reprova pela R1, mesmo fora do resultado", mede(t), ["R1"])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        (t / "registros" / "B5.csv").write_text("id,titulo\n", encoding="utf-8")
        BUS.registrar(t, id="B5", base="Base C", expressao="gama", arquivo="registros/B5.csv", agora="2026-12-15T10:50:00")
        MON.montar(t)
        caso("L5 zero no livro sem controle positivo na mesma base reprova", mede(t), ["R5"])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        parcial = json.loads((t / "resultado.parcial.json").read_text(encoding="utf-8"))
        parcial["afirmacoes"][0].pop("negativa")
        parcial["afirmacoes"][0].pop("controle_positivo")
        (t / "resultado.parcial.json").write_text(json.dumps(parcial, ensure_ascii=False), encoding="utf-8")
        MON.montar(t)
        caso("L6 afirmação apoiada numa busca de zero, sem marca de negativa, reprova", mede(t), ["R5"])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        res = json.loads((t / "resultado.json").read_text(encoding="utf-8"))
        res["buscas"] = [dict(b, no_protocolo=True, emenda=None) for b in res["buscas"]]
        res["protocolo"]["gravado_em"] = "2026-12-15T08:00:00"
        linha(t, "buscas.jsonl", {"id": "B8", "base": "Base A", "expressao": "epsilon", "data": "2026-12-15T11:00:00",
                                  "no_protocolo": False, "emenda": "E9", "registros": "registros/B1.csv", "n": 2})
        (t / "resultado.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
        caso("L7 o livro manda: resultado que reescreve busca e emenda não apaga o desvio", mede(t), ["R2"])

    with tempfile.TemporaryDirectory() as tmp:
        t = pasta_honesta(Path(tmp))
        p = json.loads((t / "resultado.parcial.json").read_text(encoding="utf-8"))
        p["buscas"] = []
        (t / "resultado.parcial.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
        try:
            MON.montar(t)
            recusou = False
        except ValueError:
            recusou = True
        caso("L8 montar recusa parte escrita à mão que traga buscas, emendas ou protocolo", recusou, True)

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "protocolo.md").write_text("x", encoding="utf-8")
        PROT.gravar(t, agora="2026-12-15T09:00:00")
        (t / "r.csv").write_text("id\n1\n", encoding="utf-8")
        try:
            BUS.registrar(t, id="B1", base="A", expressao="x", arquivo="r.csv", agora="2026-12-15T10:00:00",
                          brutos=["brutos/nao_existe.json"])
            recusou = False
        except (ValueError, FileNotFoundError):
            recusou = True
        caso("L9 registrar recusa bruto que não existe", recusou, True)
else:
    caso("L ferramentas do livro presentes", [n for n, m in zip(("protocolo", "registrar_busca", "montar_resultado"), (PROT, BUS, MON)) if m is None], [])


total = sum(1 for _ in open(__file__, encoding="utf-8") if _.lstrip().startswith("caso(") or "caso(f" in _)
print(f"\n{'FALHOU' if falhas else 'PASSOU'}: {len(falhas)} falha(s)")
for f in falhas:
    print(" -", f)
sys.exit(1 if falhas else 0)
