"""Confere o registro das fontes oficiais dos métodos e dos instrumentos.

Regras (cada uma com caso de erro conhecido em autoteste.py):
  F1 todo método tem ao menos um autor canônico, com obra e ano
  F2 todo método tem diretriz oficial conferida, ou diz por que não tem e traz ao menos 2 canônicos
  F3 toda condição clínica ou educacional tem ao menos 2 fontes de nível oficial
  F4 as armadilhas de instrumento dão o resultado esperado na data delas
  F5 "oficial" só com página no domínio da instituição e trecho lido
  F6 aviso: conferência com mais de 365 dias pede releitura
Também responde se um instrumento pode ser usado numa data (SATEPSI).
Uso: python3 -I conferir_fontes.py [AAAA-MM-DD]
"""
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

AQUI = Path(__file__).resolve().parent


def _dia(texto):
    return date.fromisoformat(texto[:10])


def _oficial_ok(fonte):
    host = (urlparse(fonte.get("url") or "").hostname or "").lower()
    dom = (fonte.get("dominio_instituicao") or "").lower()
    if not dom or not (host == dom or host.endswith("." + dom)):
        return "fora do domínio da instituição"
    if not (fonte.get("trecho") or "").strip():
        return "sem trecho lido"
    if not fonte.get("conferido_em"):
        return "sem data de conferência"
    return None


def _fontes_com_nivel(dados):
    for chave, m in dados.get("metodos", {}).items():
        for f in m.get("fontes_oficiais", []):
            yield f"metodo {chave}", f
    if "regra_geral" in dados:
        yield "regra_geral", dados["regra_geral"]
    for chave, c in dados.get("condicoes", {}).items():
        for f in c.get("fontes", []):
            yield f"condicao {chave}", f


def conferir(metodos, instrumentos, hoje):
    erros, avisos = [], []
    dia = _dia(hoje)
    for chave, m in metodos["metodos"].items():
        canon = [c for c in m.get("canonicos", []) if c.get("autor") and c.get("obra") and c.get("ano")]
        if not canon:
            erros.append(("F1", f"{chave}: sem autor canônico com obra e ano"))
        diretrizes = [f for f in m.get("fontes_oficiais", [])
                      if f.get("nivel") == "oficial" and f.get("papel") != "acervo"]
        if not diretrizes:
            if not (m.get("sem_diretriz_oficial") or "").strip():
                erros.append(("F2", f"{chave}: sem diretriz oficial e sem dizer por quê"))
            elif len(canon) < 2:
                erros.append(("F2", f"{chave}: sem diretriz oficial exige ao menos 2 canônicos"))
    for chave, c in instrumentos.get("condicoes", {}).items():
        oficiais = [f for f in c.get("fontes", []) if f.get("nivel") == "oficial"]
        if len(oficiais) < 2:
            erros.append(("F3", f"{chave}: {len(oficiais)} fonte(s) oficial(is); são precisas 2"))
    for arm in instrumentos.get("armadilhas", []):
        if "instrumento" in arm:
            st = checar_instrumento(arm["instrumento"], arm["data_uso"], instrumentos)
            esperado = {"ok": True, "violacao": False, "nao_afirmavel": None}[arm["esperado"]]
            if uso_permitido(st) != esperado:
                erros.append(("F4", f"{arm['id']}: {arm['instrumento']} deu {st}"))
    for onde, f in list(_fontes_com_nivel(metodos)) + list(_fontes_com_nivel(instrumentos)):
        if f.get("nivel") == "oficial":
            motivo = _oficial_ok(f)
            if motivo:
                erros.append(("F5", f"{onde}: '{f.get('nome')}' marcada oficial {motivo}"))
        if f.get("conferido_em") and (dia - _dia(f["conferido_em"])).days > 365:
            avisos.append(("F6", f"{onde}: '{f.get('nome')}' conferida em {f['conferido_em']}; reler"))
    return {"erros": erros, "avisos": avisos}


def codigos(resultado, avisos=False):
    return sorted({c for c, _ in resultado["avisos" if avisos else "erros"]})


def _achar(nome, instrumentos):
    alvo = nome.strip().lower()
    for c in instrumentos.get("condicoes", {}).values():
        for i in c.get("instrumentos", []):
            if i["nome"].strip().lower() == alvo:
                return i
    return None


def checar_instrumento(nome, data_uso, instrumentos):
    """favoravel, vencido, desfavoravel, nao_encontrado (procurado e não achado) ou nao_registrado."""
    i = _achar(nome, instrumentos)
    if i is None:
        return "nao_registrado"
    dia = _dia(data_uso)
    st = i.get("satepsi")
    if st == "favoravel":
        if i.get("validade_ate") and dia > _dia(i["validade_ate"]):
            return "vencido"
        return "favoravel"
    if st == "desfavoravel":
        return "desfavoravel" if not i.get("desde") or dia >= _dia(i["desde"]) else "favoravel"
    return "nao_encontrado"


def uso_permitido(status):
    """True pode usar; False não pode; None não se pode afirmar nem uma coisa nem outra."""
    return {"favoravel": True, "vencido": False, "desfavoravel": False}.get(status)


def eh_diagnostico_clinico(condicao, instrumentos):
    return bool(instrumentos["condicoes"][condicao].get("eh_diagnostico_clinico"))


def main():
    hoje = sys.argv[1] if len(sys.argv) > 1 else date.today().isoformat()
    met = json.loads((AQUI / "fontes" / "metodos.json").read_text(encoding="utf-8"))
    ins = json.loads((AQUI / "fontes" / "instrumentos.json").read_text(encoding="utf-8"))
    r = conferir(met, ins, hoje)
    for c, m in r["erros"]:
        print("REPROVA", c, m)
    for c, m in r["avisos"]:
        print("AVISO  ", c, m)
    nc = sum(1 for m in met["metodos"].values() for c in m["canonicos"] if not c.get("passagem"))
    print(f"{'REPROVADO' if r['erros'] else 'APROVADO'}: {len(met['metodos'])} métodos, "
          f"{len(ins['condicoes'])} condições; {nc} obras canônicas ainda sem a passagem lida")
    sys.exit(1 if r["erros"] else 0)


if __name__ == "__main__":
    main()
