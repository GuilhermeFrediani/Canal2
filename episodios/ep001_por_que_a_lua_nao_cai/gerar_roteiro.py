# -*- coding: utf-8 -*-
"""Gera episodios/ep001_por_que_a_lua_nao_cai/roteiro.json (fonte da verdade do episodio:
cenas, textos, numeros, tempos e narracao).

Video piloto de 20 s: Cena 3D A (7,00 s) + clipe H3 (6,04 s) + Cena 3D B (7,00 s).
Os caminhos de audio sao relativos a pasta do episodio. Se o roteiro.json atual ja tiver
duracoes de narracao medidas (gerar_audio.py), elas sao preservadas.
"""
import json, pathlib

DADOS = pathlib.Path(__file__).resolve().parent
FPS_3D = 30
DUR_A = 7.0
DUR_B = 7.0
H3_FRAMES = 145
H3_DUR = H3_FRAMES / 24.0          # 6.041667 s
T_H3 = DUR_A                        # 7.0
T_B = T_H3 + H3_DUR                 # 13.041667
DUR_TOTAL = T_B + DUR_B             # 20.041667

_antigo = json.loads((DADOS / "roteiro.json").read_text(encoding="utf-8")) if (DADOS / "roteiro.json").exists() else {}
_durs = {n["id"]: n.get("duracao_s") for n in _antigo.get("narracao", [])}

roteiro = {
    "titulo": "Por que a Lua não cai?",
    "canal": "Canal 2",
    "tema": "astronomia",
    "formato": "vídeo curto didático (20 s): cena 3D cartoon + clipe H3 + narração + música",
    "duracao_alvo_s": 20.0,
    "duracao_final_s": round(DUR_TOTAL, 3),
    "fps_final": 30,
    "resolucao_final": [1280, 720],
    "numeros": {
        "distancia_terra_lua_km": 384400,
        "periodo_orbital_dias": 27.3,
        "velocidade_orbital_kmh": 3680,
        "queda_por_segundo_mm": 1.5,
    },
    "cenas": [
        {
            "id": "cena1", "tipo": "3d", "shot": "A",
            "inicio_s": 0.0, "fim_s": DUR_A, "duracao_s": DUR_A, "frames": int(round(DUR_A * FPS_3D)), "fps": FPS_3D,
            "titulo": "Por que a Lua não cai?",
            "titulo_html": "Por que a Lua <span class=\"destaque\">não cai?</span>",
            "chamada": "A Lua cai sem parar...",
            "textos": {
                "tarja": "CANAL 2 · CIÊNCIA EM 20 SEGUNDOS",
                "rodape": "384.400 km de distância  ·  27,3 dias por volta",
                "legenda_numeros": ["384.400 km", "27,3 dias"],
            },
            "numeros_animados": [
                {"id": "dist", "rotulo": "distância da Terra", "valor": 384400, "sufixo": " km", "casas": 0, "t_inicio": 0.6, "t_fim": 1.8},
                {"id": "per", "rotulo": "uma volta completa", "valor": 27.3, "sufixo": " dias", "casas": 1, "t_inicio": 3.2, "t_fim": 4.4},
            ],
        },
        {
            "id": "cena2", "tipo": "h3", "inicio_s": T_H3, "fim_s": T_B, "duracao_s": H3_DUR, "frames": H3_FRAMES, "fps": 24,
            "arquivo": "clipes_h3/h3_lua_orbita.mp4",
            "seed": 8001,
            "titulo": "A Lua em órbita",
            "legenda": "uma queda que nunca chega ao chão",
            "frames_gerados_h3": 158,
            "duracao_gerada_h3_s": 6.683,
            "frames_usados_no_final": 181,
            "obs": "H3 entregou 158 frames (6,683 s a 24 fps); usados 145 frames = 181 frames a 30 fps (6,042 s) para fechar 20,04 s",
        },
        {
            "id": "cena3", "tipo": "3d", "shot": "B",
            "inicio_s": T_B, "fim_s": DUR_TOTAL, "duracao_s": DUR_B, "frames": int(round(DUR_B * FPS_3D)), "fps": FPS_3D,
            "titulo": "Ela cai... e erra o alvo.",
            "titulo_html": "Ela cai... e <span class=\"ciano\">erra o alvo.</span>",
            "chamada": "Sempre.",
            "textos": {
                "tarja": "CANAL 2 · CIÊNCIA EM 20 SEGUNDOS",
                "rodape": "gravidade puxa para baixo · velocidade lateral de 3.680 km/h",
                "legenda_numeros": ["3.680 km/h", "≈ 1,5 mm/s"],
                "final": "Ela cai... e erra o alvo. Sempre.",
                "final_html": "Ela cai... e erra o alvo. <span class=\"amarelo\">Sempre.</span>",
                "banner_t_inicio": 4.15,
            },
            "numeros_animados": [
                {"id": "vel", "rotulo": "velocidade para o lado", "valor": 3680, "sufixo": " km/h", "casas": 0, "t_inicio": 0.35, "t_fim": 1.55},
                {"id": "queda", "rotulo": "queda em direção à Terra", "valor": 1.5, "sufixo": " mm/s", "casas": 1, "t_inicio": 1.9, "t_fim": 3.0},
            ],
        },
    ],
    "narracao": [
        {"id": "n1", "inicio_s": 0.25, "rate": "+18%", "texto": "Por que a Lua não cai? A Lua cai, sim! A cada segundo, ela cai quase um milímetro e meio em direção à Terra.",
         "texto_tela": "Por que a Lua não cai? A Lua cai, sim! A cada segundo, cai quase 1,5 mm em direção à Terra.",
         "arquivo": "audio/narracao_n1.mp3", "voz": "pt-BR-FranciscaNeural", "duracao_s": _durs.get("n1")},
        {"id": "n2", "inicio_s": round(T_H3 + 0.15, 3), "rate": "+22%", "texto": "Mas ela anda a três mil seiscentos e oitenta quilômetros por hora para o lado. Resultado: erra o alvo.",
         "texto_tela": "Mas ela anda a 3.680 km/h para o lado. Resultado: erra o alvo.",
         "arquivo": "audio/narracao_n2.mp3", "voz": "pt-BR-FranciscaNeural", "duracao_s": _durs.get("n2")},
        {"id": "n3", "inicio_s": round(T_B + 0.25, 3), "rate": "+12%", "texto": "É uma queda que nunca chega ao chão. Uma volta completa leva vinte e sete vírgula três dias.",
         "texto_tela": "É uma queda que nunca chega ao chão. Uma volta completa leva 27,3 dias.",
         "arquivo": "audio/narracao_n3.mp3", "voz": "pt-BR-FranciscaNeural", "duracao_s": _durs.get("n3")},
    ],
    "musica": {"arquivo": "audio/musica.wav", "volume": 0.16, "duracao_s": round(DUR_TOTAL, 3), "descricao": "leito sintetizado em Lá menor, 100 bpm, arpejo suave + pad"},
    "audio_h3": {"no_final": "silenciado (trilha e narração próprias)"},
}

(DADOS / "roteiro.json").write_text(json.dumps(roteiro, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("roteiro.json OK | duracao_final_s =", round(DUR_TOTAL, 3), "| T_B =", round(T_B, 3), "| duracoes preservadas:", _durs)
