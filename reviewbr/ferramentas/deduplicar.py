"""Junta os arquivos brutos das buscas numa triagem, marcando duplicatas por DOI ou título.

A triagem sai com estado vazio para decidir (incluido, excluido com motivo) e duplicatas já
marcadas. Nenhum registro some: todo registro termina em exatamente um estado.
Uso: python3 -I deduplicar.py PASTA bruto1.csv bruto2.csv ... [--saida triagem.csv]
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ler_csv  # noqa: E402


def chave_titulo(t):
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t)).strip()


def chave_doi(d):
    d = (d or "").strip().lower()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d)


def deduplicar(pasta, arquivos, saida="triagem.csv"):
    pasta = Path(pasta)
    vistos, linhas, dup = set(), [], 0
    for arq in arquivos:
        for r in ler_csv(pasta / arq):
            chaves = {("doi", chave_doi(r.get("doi")))} if chave_doi(r.get("doi")) else set()
            chaves.add(("titulo", chave_titulo(r.get("titulo"))))
            repetido = bool(chaves & vistos)
            vistos |= chaves
            dup += repetido
            linhas.append({"id": r.get("id", ""), "origem": arq, "titulo": r.get("titulo", ""),
                           "doi": r.get("doi", ""), "estado": "duplicado" if repetido else "", "motivo": ""})
    with open(pasta / saida, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "origem", "titulo", "doi", "estado", "motivo"])
        w.writeheader()
        w.writerows(linhas)
    return {"total": len(linhas), "duplicados": dup, "unicos": len(linhas) - dup}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--saida"]
    saida = sys.argv[sys.argv.index("--saida") + 1] if "--saida" in sys.argv else "triagem.csv"
    args = [a for a in args if a != saida] if "--saida" in sys.argv else args
    if len(args) < 2:
        sys.exit(__doc__)
    print(deduplicar(args[0], args[1:], saida))
