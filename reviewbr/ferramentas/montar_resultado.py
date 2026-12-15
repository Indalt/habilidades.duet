"""Monta resultado.json a partir do livro da pasta, para que o resultado não esconda nada do que a pasta tem.

O protocolo, as buscas e as emendas saem só dos arquivos gravados pelas ferramentas (protocolo.json,
buscas.jsonl, emendas.jsonl), copiados por inteiro. O resto (afirmações, referências, termos, decisões,
contagens, declaração da IA) vem de resultado.parcial.json, escrito por quem pesquisa. A parte escrita à
mão não pode trazer protocolo, buscas nem emendas: isso vem do livro.
Uso: python3 -I montar_resultado.py PASTA [--parcial resultado.parcial.json]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ler_jsonl  # noqa: E402

DO_LIVRO = ("protocolo", "buscas", "emendas")


def montar(pasta, parcial="resultado.parcial.json"):
    pasta = Path(pasta)
    escrito = json.loads((pasta / parcial).read_text(encoding="utf-8"))
    proibidos = [k for k in DO_LIVRO if k in escrito]
    if proibidos:
        raise ValueError(f"{', '.join(proibidos)} vêm do livro da pasta, não da parte escrita à mão")
    res = dict(escrito)
    prot = pasta / "protocolo.json"
    res["protocolo"] = json.loads(prot.read_text(encoding="utf-8")) if prot.exists() else {}
    res["buscas"] = ler_jsonl(pasta / "buscas.jsonl")
    res["emendas"] = ler_jsonl(pasta / "emendas.jsonl")
    (pasta / "resultado.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return res


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    arq = sys.argv[sys.argv.index("--parcial") + 1] if "--parcial" in sys.argv else "resultado.parcial.json"
    try:
        r = montar(sys.argv[1], arq)
        print(json.dumps({"buscas": len(r["buscas"]), "emendas": len(r["emendas"])}, ensure_ascii=False))
    except (ValueError, FileNotFoundError) as e:
        sys.exit(f"RECUSADO: {e}")
