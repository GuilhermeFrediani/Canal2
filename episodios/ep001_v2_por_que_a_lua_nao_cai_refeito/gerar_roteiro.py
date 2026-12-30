# -*- coding: utf-8 -*-
"""Gera o roteiro.json do ep001_v2 (piloto da Lua refeito) no Loop de 4 Passos (Passo 6).

Estrutura (dois ciclos do loop; H3 sincronizado em "o_que_esta_em_jogo" e "drible"):
  ciclo 1: gancho_h3 (o_que) -> gancho_3d (pergunta) -> drible_h3 (drible, H3 novo) -> velocidade_3d (novo_gancho, card)
  ciclo 2: curva_3d (o_que) -> queda_3d (pergunta, card) -> final_3d (drible, banner) -> aberto_3d (novo_gancho, pergunta aos comentários)
Campos por cena: passo_storytelling, expectativa_A/subversao_B (no drible), tempo_max_cena_segundos.
O ep001 aprovado continua intocado como referência.
"""
import json
import pathlib

EP = pathlib.Path(__file__).resolve().parent
H3_GANCHO = "../ep001_por_que_a_lua_nao_cai/clipes_h3/h3_lua_orbita.mp4"
H3_DRIBLE = "clipes_h3/h3_drible.mp4"


def orbita(angulo, **kw):
    m = {"tipo": "orbita", "angulo": angulo}
    m.update(kw)
    return m


def cena3d(cid, bloco, passo, shot, angulo, titulo, fala_id, texto, motor_kw, tmax=6, **extra):
    c = {"id": cid, "tipo": "3d", "shot": shot, "bloco": bloco,
         "passo_storytelling": passo, "tempo_max_cena_segundos": tmax,
         "titulo": titulo,
         "textos": {"tarja": "CANAL 2 · A LUA", "rodape": extra.pop("rodape", "fontes e contas na descrição")},
         "motor": orbita(angulo, **motor_kw)}
    c.update(extra)
    return c


rot = {
    "titulo": "Por que a Lua não cai?",
    "canal": "Canal 2",
    "tema": "astronomia",
    "formato": "piloto no Loop de 4 Passos (Passo 6): o que está em jogo -> grande pergunta -> drible -> novo gancho",
    "timeline": {"modo": "narracao", "pre_roll_s": 0.25, "pos_roll_s": 0.7,
                 "pausa_entre_falas_s": 0.3, "duracao_min_3d_s": 4.0, "offset_h3_s": 0.15},
    "duracao_final_s": 0,
    "fps_final": 30,
    "resolucao_final": [1280, 720],
    "blocos": [
        {"nome": "ciclo1", "alvo": "0:00–0:18", "cenas": ["gancho_h3", "gancho_3d", "drible_h3", "velocidade_3d"],
         "regra": "loop 4 passos completo; H3 no que está em jogo e no drible"},
        {"nome": "ciclo2", "alvo": "0:18–0:42", "cenas": ["curva_3d", "queda_3d", "final_3d", "aberto_3d"],
         "regra": "segundo ciclo até a pergunta aos comentários"},
    ],
    "cenas": [
        {"id": "gancho_h3", "tipo": "h3", "bloco": "ciclo1", "passo_storytelling": "o_que_esta_em_jogo",
         "tempo_max_cena_segundos": 4, "arquivo": H3_GANCHO, "duracao_s": 4.0,
         "titulo": "Meteoros caindo sobre o oceano, Lua ao fundo (clipe do piloto)",
         "expectativa_A": "A Lua está quieta no céu, longe de qualquer perigo.",
         "subversao_B": "Ela está caindo em direção à Terra agora — e sempre esteve."},
        cena3d("gancho_3d", "ciclo1", "grande_pergunta", "C", "aberto", "Por que ela não bate na Terra?",
               "g2", "Mas ela nunca chega nela. Por quê?",
               {"overlay": {"modo": "limpo"},
                "universo": {"orbita": {"R": 3.1, "centro": [0.9, -0.4, 0], "theta_inicio": 2.6, "theta_vel": -0.35}},
                "anotacoes": [{"classe": "vel", "texto": "voa para o lado", "direcao": "velocidade", "extra": 0.4,
                               "dy": -26, "t_in": 0.5, "t_out": 4.0}]},
               rodape="a pergunta que o vídeo responde"),
        {"id": "drible_h3", "tipo": "h3", "bloco": "ciclo1", "passo_storytelling": "drible",
         "tempo_max_cena_segundos": 5, "arquivo": H3_DRIBLE, "duracao_s": 5.0,
         "titulo": "Lua riscando de lado ao redor da Terra, com trilha luminosa (H3 novo)",
         "expectativa_A": "A gravidade puxa a Lua para a Terra — então ela deveria cair nela.",
         "subversao_B": "Ela também voa para o lado, tão rápido que a gravidade só curva esse voo: a Lua está sempre caindo, mas nunca chega."},
        cena3d("velocidade_3d", "ciclo1", "novo_gancho", "D", "close", "3.679 km/h para o lado",
               "c1", "São 3.679 quilômetros por hora para o lado. Mas e a queda dela?",
               {"overlay": {"modo": "limpo"},
                "universo": {"orbita": {"R": 3.3, "centro": [-0.8, -0.2, 0], "theta_inicio": -0.9, "theta_vel": 0.45},
                             "camera": {"pos_ini": [0.4, 0.6, 7.4], "pos_fim": [0.7, 0.45, 7.0],
                                        "look_ini": [-0.3, -0.15, 0], "look_fim": [-0.2, -0.15, 0]},
                             "setas": {"gravidade": {"visivel": False}}}},
               rodape="velocidade orbital média · NASA NSSDC",
               numeros_animados=[{"rotulo": "VELOCIDADE ORBITAL", "valor": 3679, "sufixo": " km/h", "casas": 0,
                                  "t_inicio": 0.9, "t_fim": 3.2}]),
        cena3d("curva_3d", "ciclo2", "o_que_esta_em_jogo", "E", "primeira_pessoa", "A cada segundo, ela cai",
               "m1", "A cada segundo, a Terra puxa — e ela cai 1,4 milímetros.",
               {"overlay": {"modo": "limpo"},
                "universo": {"orbita": {"R": 3.0, "centro": [0.0, 0.0, 0], "theta_inicio": 1.2, "theta_vel": 0.45}},
                "anotacoes": [{"classe": "grav", "texto": "puxão da Terra", "direcao": "gravidade", "extra": 0.6,
                               "dy": -24, "t_in": 0.7, "t_out": 4.4}]},
               rodape="queda no 1º segundo (derivado) · NASA NSSDC",
               numeros_animados=[{"rotulo": "QUEDA NO 1º SEGUNDO", "valor": 1.4, "sufixo": " mm", "casas": 1,
                                  "t_inicio": 2.4, "t_fim": 4.4}]),
        cena3d("queda_3d", "ciclo2", "grande_pergunta", "F", "rasante", "Um mês depois, a volta fecha",
               "v1", "É essa queda minúscula que, no fim do mês, fecha a volta inteira.",
               {"overlay": {"modo": "limpo"},
                "universo": {"orbita": {"R": 3.4, "centro": [0.6, -0.5, 0], "theta_inicio": 2.2, "theta_vel": -0.3}}},
               rodape="período orbital · NASA NSSDC",
               numeros_animados=[{"rotulo": "VOLTA COMPLETA", "valor": 27.3, "sufixo": " dias", "casas": 1,
                                  "t_inicio": 2.6, "t_fim": 4.8}]),
        cena3d("final_3d", "ciclo2", "drible", "G", "aberto", "Caindo, ela sempre erra",
               "f1", "Ela não cai na Terra porque, caindo, sempre erra o alvo.",
               {"overlay": {"modo": "banner", "banner_t_inicio": 2.8},
                "universo": {"orbita": {"R": 3.2, "centro": [-0.6, -0.3, 0], "theta_inicio": 0.4, "theta_vel": -0.4}}},
               textos={"tarja": "CANAL 2 · A LUA", "rodape": "fontes e contas na descrição",
                       "final": "caindo, ela sempre erra o alvo.",
                       "final_html": "caindo, ela sempre <span class=\"amarelo\">erra o alvo.</span>",
                       "banner_t_inicio": 2.8},
               expectativa_A="Se a Lua está caindo na Terra o tempo todo, ela deveria bater nela.",
               subversao_B="A queda vira curva: caindo sem parar, ela erra o alvo para sempre."),
        cena3d("aberto_3d", "ciclo2", "novo_gancho", "H", "close", "E se ela parasse?",
               "f2", "E se ela parasse de se mover para o lado? Conta aí nos comentários.",
               {"overlay": {"modo": "legenda", "legenda_janela": [0.4, None, 0.35]},
                "universo": {"orbita": {"R": 3.0, "centro": [0.5, -0.3, 0], "theta_inicio": 1.8, "theta_vel": -0.5}}},
               chamada="E se ela parasse? Comenta aí."),
    ],
    "narracao": [
        {"id": "g1", "cena_id": "gancho_h3", "texto": "A Lua está caindo na Terra. Agora, neste segundo.", "arquivo": "audio/g1.mp3"},
        {"id": "g2", "cena_id": "gancho_3d", "texto": "Mas ela nunca chega nela. Por quê?", "arquivo": "audio/g2.mp3"},
        {"id": "d1", "cena_id": "drible_h3", "texto": "Porque ela também voa para o lado — e a gravidade só curva esse voo.", "arquivo": "audio/d1.mp3"},
        {"id": "c1", "cena_id": "velocidade_3d", "texto": "São 3.679 quilômetros por hora para o lado. Mas e a queda dela?", "arquivo": "audio/c1.mp3"},
        {"id": "m1", "cena_id": "curva_3d", "texto": "A cada segundo, a Terra puxa — e ela cai 1,4 milímetros.", "arquivo": "audio/m1.mp3"},
        {"id": "v1", "cena_id": "queda_3d", "texto": "É essa queda minúscula que, no fim do mês, fecha a volta inteira.", "arquivo": "audio/v1.mp3"},
        {"id": "f1", "cena_id": "final_3d", "texto": "Ela não cai na Terra porque, caindo, sempre erra o alvo.", "arquivo": "audio/f1.mp3"},
        {"id": "f2", "cena_id": "aberto_3d", "texto": "E se ela parasse de se mover para o lado? Conta aí nos comentários.", "arquivo": "audio/f2.mp3"},
    ],
    "musica": {"arquivo": "audio/musica.wav", "volume": 0.16, "duracao_s": 0},
}
(EP / "roteiro.json").write_text(json.dumps(rot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("roteiro gerado:", EP / "roteiro.json")
