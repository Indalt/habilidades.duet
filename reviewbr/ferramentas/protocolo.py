"""Grava o protocolo antes dos dados: hash do arquivo e hora, em protocolo.json.

Depois da primeira busca ou coleta registrada, o protocolo não se regrava: mudança vira emenda
(registrar_busca.py --emenda ID --motivo "...").
Uso: python3 -I protocolo.py PASTA [--arquivo protocolo.md]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import agora_iso, ler_jsonl, sha256  # noqa: E402


def gravar(pasta, arquivo="protocolo.md", agora=None, tentar=False):
    pasta = Path(pasta)
    if ler_jsonl(pasta / "buscas.jsonl"):
        if tentar:
            return None
        raise ValueError("já há busca registrada: o protocolo não se regrava; registre uma emenda")
    alvo = pasta / arquivo
    if not alvo.exists():
        raise FileNotFoundError(f"{alvo} não existe")
    reg = {"arquivo": arquivo, "sha256": sha256(alvo), "gravado_em": agora or agora_iso()}
    (pasta / "protocolo.json").write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return reg


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    arq = sys.argv[sys.argv.index("--arquivo") + 1] if "--arquivo" in sys.argv else "protocolo.md"
    try:
        print(json.dumps(gravar(sys.argv[1], arq), ensure_ascii=False))
    except (ValueError, FileNotFoundError) as e:
        sys.exit(f"RECUSADO: {e}")
