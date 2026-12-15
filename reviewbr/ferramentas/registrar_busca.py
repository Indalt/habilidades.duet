"""Registra uma busca ou coleta executada: base, expressão, hora, arquivo bruto, contagem e hash.

O arquivo de registros (CSV com cabeçalho, uma linha por registro devolvido) sai do que a base
devolveu. A resposta crua da base fica em brutos/, sem edição, e cada arquivo dela é citado aqui
(--bruto, uma vez por arquivo), com o hash. Busca fora do protocolo só entra com emenda e motivo.
Uso: python3 -I registrar_busca.py PASTA --id B1 --base "..." --expressao "..." --arquivo registros/B1.csv
         [--bruto brutos/B1.json ...] [--emenda E1 --motivo "..."] [--papel controle_positivo]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import agora_iso, anexar_jsonl, ler_csv, ler_jsonl, sha256  # noqa: E402


def registrar(pasta, id, base, expressao, arquivo, agora=None, emenda=None, motivo=None,
              fora_do_protocolo=False, papel=None, tentar=False, brutos=None):
    pasta = Path(pasta)
    if any(b["id"] == id for b in ler_jsonl(pasta / "buscas.jsonl")):
        if tentar:
            return None
        raise ValueError(f"busca {id} já registrada")
    if emenda and not (motivo or "").strip():
        raise ValueError("emenda sem motivo")
    if fora_do_protocolo and not emenda:
        raise ValueError("busca fora do protocolo precisa de emenda com motivo")
    citados = []
    for b in brutos or []:
        if not (pasta / b).is_file():
            raise FileNotFoundError(f"bruto {b} não existe")
        citados.append({"arquivo": b, "sha256": sha256(pasta / b)})
    quando = agora or agora_iso()
    if emenda:
        anexar_jsonl(pasta / "emendas.jsonl", {"id": emenda, "data": quando, "motivo": motivo, "busca": id})
    reg = {"id": id, "base": base, "expressao": expressao, "data": quando,
           "no_protocolo": not emenda, "emenda": emenda, "registros": arquivo,
           "n": len(ler_csv(pasta / arquivo)), "sha256": sha256(pasta / arquivo),
           "sem_protocolo": not (pasta / "protocolo.json").exists()}
    if citados:
        reg["brutos"] = citados
    if papel:
        reg["papel"] = papel
    anexar_jsonl(pasta / "buscas.jsonl", reg)
    return reg


def _arg(nome):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else None


def _args(nome):
    return [sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == nome]


if __name__ == "__main__":
    if len(sys.argv) < 2 or not all(_arg(n) for n in ("--id", "--base", "--expressao", "--arquivo")):
        sys.exit(__doc__)
    try:
        r = registrar(sys.argv[1], _arg("--id"), _arg("--base"), _arg("--expressao"), _arg("--arquivo"),
                      emenda=_arg("--emenda"), motivo=_arg("--motivo"), papel=_arg("--papel"),
                      brutos=_args("--bruto"))
        print(json.dumps(r, ensure_ascii=False))
    except (ValueError, FileNotFoundError) as e:
        sys.exit(f"RECUSADO: {e}")
