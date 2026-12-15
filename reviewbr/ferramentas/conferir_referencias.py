"""Confere cada DOI citado no resultado: se existe, título, resumo e retratação.

Grava conferencias.json, que o verificador usa como fato. O que a rede não deixar conferir
fica de fora do arquivo e conta como não conferido: nunca se completa por memória.
Fontes, nesta ordem: a ficha do DOI no Crossref (api.crossref.org/works/DOI) e, se ela não
responder, a negociação de conteúdo do próprio doi.org. A ausência de aviso de retratação no
Crossref não prova que não houve retratação; o campo 'fonte_retratacao' diz onde se olhou.
Para fonte sem DOI (livro, página, lei), grave à mão em conferencias.json o texto lido, com
endereço e data, e o verificador confere o trecho contra esse texto.
Uso: python3 -I conferir_referencias.py PASTA
"""
import html
import json
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import agora_iso  # noqa: E402

RETRATACAO = {"retraction", "removal", "withdrawal"}


def normalizar_doi(d):
    d = (d or "").strip().lower()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d)


def _norm(t):
    t = unicodedata.normalize("NFC", t or "").lower()
    return re.sub(r"\s+", " ", t).strip()


def trecho_confere(trecho, texto):
    t = _norm(trecho)
    return bool(t) and t in _norm(texto)


def interpretar_csl(ficha):
    if not ficha:
        return {"existe": False}
    titulo = ficha.get("title")
    if isinstance(titulo, list):
        titulo = titulo[0] if titulo else ""
    resumo = html.unescape(re.sub(r"<[^>]+>", " ", ficha.get("abstract") or ""))
    resumo = re.sub(r"\s+", " ", resumo).strip()
    retratado = any((u.get("type") or "").lower() in RETRATACAO for u in ficha.get("updated-by", []) or [])
    return {"existe": True, "titulo": titulo or "", "texto": resumo, "retratado": retratado}


def _baixar(url, aceitar="application/json"):
    req = urllib.request.Request(url, headers={"Accept": aceitar, "User-Agent": "conferir-referencias/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        raise


def consultar(doi):
    """Devolve o registro da conferência, ou None se a rede não deixou conferir."""
    try:
        dados = _baixar(f"https://api.crossref.org/works/{doi}")
        if dados == {}:
            ficha = None
        else:
            ficha = dados.get("message")
        reg = interpretar_csl(ficha)
        reg["fonte"] = "api.crossref.org"
        reg["fonte_retratacao"] = "crossref updated-by"
    except Exception:
        try:
            ficha = _baixar(f"https://doi.org/{doi}", "application/vnd.citationstyles.csl+json")
            reg = interpretar_csl(ficha or None)
            reg["fonte"] = "doi.org"
            reg["fonte_retratacao"] = "não conferida"
        except Exception:
            return None
    reg["conferido_em"] = agora_iso()
    return reg


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pasta = Path(sys.argv[1])
    res = json.loads((pasta / "resultado.json").read_text(encoding="utf-8"))
    arq = pasta / "conferencias.json"
    conf = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {"referencias": {}}
    falhas = []
    for r in res.get("referencias", []):
        if r.get("tipo") != "doi":
            continue
        doi = normalizar_doi(r["valor"])
        reg = consultar(doi)
        if reg is None:
            falhas.append(doi)
            continue
        conf["referencias"][r["valor"]] = reg
    arq.write_text(json.dumps(conf, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"conferidos: {len(conf['referencias'])}; sem rede para: {', '.join(falhas) or 'nenhum'}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
