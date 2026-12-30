# -*- coding: utf-8 -*-
"""Utilidades compartilhadas pelos scripts do pipeline do Canal 2."""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONFIG_PATH = RAIZ / "config" / "canal.json"


def carregar_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def ler_json(caminho):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def escrever_json(caminho, dados):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def resolver_episodio(valor=None):
    """Aceita nome da pasta em episodios/, caminho relativo a raiz ou caminho absoluto."""
    cfg = carregar_config()
    nome = valor or cfg.get("episodio_padrao")
    if not nome:
        raise SystemExit("ERRO: informe --episodio (config/canal.json nao define episodio_padrao)")
    p = Path(nome)
    if not p.is_absolute():
        cand = RAIZ / "episodios" / nome
        if cand.exists():
            p = cand
        else:
            cand2 = RAIZ / nome
            p = cand2 if cand2.exists() else cand
    p = p.resolve()
    if not p.is_dir():
        raise SystemExit(f"ERRO: episodio nao encontrado: {p}")
    if not (p / "roteiro.json").exists():
        raise SystemExit(f"ERRO: roteiro.json ausente em: {p}")
    return p
