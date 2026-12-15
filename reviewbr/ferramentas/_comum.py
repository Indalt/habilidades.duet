"""Funções pequenas que as ferramentas dividem. Só biblioteca padrão."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def agora_iso():
    return datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None).isoformat()


def sha256(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def ler_csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ler_jsonl(caminho):
    p = Path(caminho)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def anexar_jsonl(caminho, obj):
    with open(caminho, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
