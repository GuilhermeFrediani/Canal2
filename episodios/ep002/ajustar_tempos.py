# -*- coding: utf-8 -*-
"""Ajusta os tempos de overlay (cards/banner) do ep002 para casar com as durações reais das falas (timeline.json)."""
import json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
ep = pathlib.Path(__file__).resolve().parent
rot = ep / "roteiro.json"
r = json.loads(rot.read_text(encoding="utf-8"))

# Posições relativas (s de cena) das palavras-chave de cada fala, a partir das durações medidas no timeline.json
ajustes = {
    "gancho_3d": {  # cena 6.0-24.3 s; g2 (17.232 s) começa em 0.25
        "cards": [
            {"id": "n1", "t_inicio": 0.8, "t_fim": 2.8},   # "382 kg" (~0.9 s na fala)
            {"id": "n2", "t_inicio": 7.0, "t_fim": 9.0},   # "cinquenta anos" (~7.1 s)
        ],
        "banner_t_inicio": 13.0,
    },
    "contexto_3d": {  # cena 24.3-89.1 s; c1 0.25, c2 27.65, c3 43.14 (relativos)
        "cards": [
            {"id": "n1", "t_inicio": 7.0, "t_fim": 11.0},  # "sessenta centímetros" (~7.2 s em c1)
            {"id": "n2", "t_inicio": 44.0, "t_fim": 48.0}, # "mais de cinco décadas" (~43.5 s em c3)
            {"id": "n3", "t_inicio": 52.0, "t_fim": 58.0}, # "1,4 × 10²¹ kg" (~52.3 s em c3)
        ],
    },
    "mecanismo_1": {  # cena 89.1-205.57 s; m1 0.25, m2 32.93, m3 69.25, m4 93.72
        "cards": [
            {"id": "n1", "t_inicio": 58.0, "t_fim": 63.0}, # "pelo menos um por cento" (~58.5 s em m2)
            {"id": "n2", "t_inicio": 96.0, "t_fim": 102.0},# "vinte vezes" (~96.5 s em m3)
        ],
    },
    "mecanismo_2": {  # cena 205.57-258.7 s; m5 0.25, m6 33.48
        "cards": [
            {"id": "n1", "t_inicio": 8.0, "t_fim": 13.0},  # "enxofre trinta e três" (~9 s em m5)
            {"id": "n2", "t_inicio": 34.0, "t_fim": 39.0}, # delta34S (~34.2 s em m6)
        ],
        "banner_t_inicio": 47.0,
    },
    "virada_3d": {  # cena 264.7-298.7 s; v2 0.25, v3 12.17
        "cards": [
            {"id": "n1", "t_inicio": 1.0, "t_fim": 4.0},   # "tamanho de Marte" (~1.2 s em v2)
        ],
        "banner_t_inicio": 24.0,
    },
    "conclusao_3d": {  # cena 304.7-343.77 s; f1 0.25, f2 25.8
        "cards": [
            {"id": "n1", "t_inicio": 1.5, "t_fim": 4.5},   # recap meteoritos no resumo (f1)
            {"id": "n2", "t_inicio": 6.5, "t_fim": 9.5},   # recap 382 kg no resumo (f1)
        ],
    },
}
for cena in r["cenas"]:
    cid = cena.get("id")
    if cid not in ajustes:
        continue
    a = ajustes[cid]
    cards = {c["id"]: c for c in a.get("cards", [])}
    for card in cena.get("numeros_animados", []):
        if card.get("id") in cards:
            card.update(cards[card["id"]])
    if "banner_t_inicio" in a:
        cena.setdefault("textos", {})["banner_t_inicio"] = a["banner_t_inicio"]
        ov = cena.get("motor", {}).get("overlay")
        if isinstance(ov, dict):
            ov["banner_t_inicio"] = a["banner_t_inicio"]

rot.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("tempos de overlay ajustados para", len(ajustes), "cenas")
