# -*- coding: utf-8 -*-
"""Gera o roteiro.json do ep003 (teste de tema novo: biologia microscópica, Passo 7).

Tema: um glóbulo branco (macrófago) caçando uma bactéria — exercita a arquitetura modular:
preset_luz microscopio, material organico_fresnel + deslocamento no glóbulo, PBR na bactéria,
partículas em fluxo "dados", DOF opcional e movimentos de câmera variados. Loop de 4 Passos em 2 ciclos,
H3 sincronizado em o_que_esta_em_jogo e drible. Fatos em fontes.json (NCBI/ASU).
"""
import json
import pathlib

EP = pathlib.Path(__file__).resolve().parent

BASE_MICRO = {
    "preset_luz": "microscopio",
    "particulas": {"visivel": True, "velocidade": 0.7, "fluxo": "dados", "cor": [1.0, 0.55, 0.45], "tamanho": 0.05},
    "universo": {
        "corpo_central": {"textura": "cor", "cor": "#e6e1d4", "escala": 1.5, "material": "organico_fresnel",
                          "deslocamento": {"amplitude": 0.05, "frequencia": 2.2, "velocidade": 1.0}},
        "satelite": {"textura": "cor", "cor": "#69b84c", "escala": 0.42, "material": "pbr"},
        "setas": {"gravidade": {"visivel": False}},
    },
}


def cena3d(cid, bloco, passo, shot, angulo, titulo, motor_extra, tmax=6, **extra):
    motor = {"tipo": "orbita", "angulo": angulo, "preset_luz": BASE_MICRO["preset_luz"],
             "particulas": BASE_MICRO["particulas"]}
    motor.update(motor_extra)
    c = {"id": cid, "tipo": "3d", "shot": shot, "bloco": bloco,
         "passo_storytelling": passo, "tempo_max_cena_segundos": tmax,
         "titulo": titulo,
         "textos": {"tarja": "CANAL 2 · MICROSCÓPIO", "rodape": extra.pop("rodape", "fontes na descrição")},
         "motor": motor}
    c.update(extra)
    return c


def universo(**kw):
    u = {"corpo_central": dict(BASE_MICRO["universo"]["corpo_central"]),
         "satelite": dict(BASE_MICRO["universo"]["satelite"]),
         "setas": {"gravidade": {"visivel": False}}}
    u.update(kw)
    return u


rot = {
    "titulo": "O glóbulo branco que vira caçador",
    "canal": "Canal 2",
    "tema": "biologia microscópica",
    "formato": "teste de tema novo (Passo 7): Loop de 4 Passos + preset microscopio + materiais orgânico/PBR",
    "timeline": {"modo": "narracao", "pre_roll_s": 0.25, "pos_roll_s": 0.7,
                 "pausa_entre_falas_s": 0.3, "duracao_min_3d_s": 4.0, "offset_h3_s": 0.15},
    "duracao_final_s": 0, "fps_final": 30, "resolucao_final": [1280, 720],
    "blocos": [
        {"nome": "ciclo1", "alvo": "0:00–0:20", "cenas": ["gancho_h3", "pergunta_3d", "drible_h3", "tamanho_3d"]},
        {"nome": "ciclo2", "alvo": "0:20–0:42", "cenas": ["parede_3d", "engole_3d", "final_3d", "aberto_3d"]},
    ],
    "cenas": [
        {"id": "gancho_h3", "tipo": "h3", "bloco": "ciclo1", "passo_storytelling": "o_que_esta_em_jogo",
         "tempo_max_cena_segundos": 4, "arquivo": "clipes_h3/h3_sangue.mp4", "duracao_s": 4.0,
         "titulo": "Corrente sanguínea em disparada, glóbulo branco ao fundo (H3)",
         "expectativa_A": "Dentro do sangue, está tudo calmo e sob controle.",
         "subversao_B": "Uma bactéria acabou de invadir a corrente sanguínea."},
        cena3d("pergunta_3d", "ciclo1", "grande_pergunta", "C", "aberto", "Quem caça a invasora?",
               {"movimento_camera": "orbital_focus", "overlay": {"modo": "limpo"},
                "universo": universo(orbita={"R": 3.2, "centro": [0.7, -0.3, 0], "theta_inicio": 0.7, "theta_vel": 0.45}),
                "anotacoes": [{"classe": "vel", "texto": "a caçadora se aproxima", "direcao": "velocidade",
                               "extra": 0.35, "dy": -26, "t_in": 0.6, "t_out": 4.4}]},
               rodape="macrófagos patrulham os tecidos · NCBI"),
        {"id": "drible_h3", "tipo": "h3", "bloco": "ciclo1", "passo_storytelling": "drible",
         "tempo_max_cena_segundos": 6, "arquivo": "clipes_h3/h3_engolida.mp4", "duracao_s": 5.5,
         "titulo": "Glóbulo branco envolvendo uma bactéria com pseudópodes (H3)",
         "expectativa_A": "O glóbulo branco ataca a bactéria com veneno, como um antibiótico.",
         "subversao_B": "Ele não envenena nada: abraça a bactéria com a própria membrana e a engole inteira, viva."},
        cena3d("tamanho_3d", "ciclo1", "novo_gancho", "D", "close", "Um gigante de 21 micrômetros",
               {"movimento_camera": "cut_zoom", "overlay": {"modo": "limpo"},
                "universo": universo(orbita={"R": 3.3, "centro": [-0.6, -0.2, 0], "theta_inicio": -0.8, "theta_vel": 0.45},
                                     camera={"pos_ini": [0.4, 0.6, 7.6], "pos_fim": [0.7, 0.45, 7.2],
                                             "look_ini": [-0.3, -0.15, 0], "look_fim": [-0.2, -0.15, 0]}),
                "pos": {"dof": {"visivel": True, "abertura": 0.0006, "maxblur": 0.006}}},
               rodape="tamanho do macrófago · ASU / NCBI",
               numeros_animados=[{"rotulo": "DIÂMETRO DO MACRÓFAGO", "valor": 21, "sufixo": " µm", "casas": 0,
                                  "t_inicio": 1.6, "t_fim": 3.8}]),
        cena3d("parede_3d", "ciclo2", "o_que_esta_em_jogo", "E", "primeira_pessoa", "A parede avança",
               {"overlay": {"modo": "limpo"},
                "universo": universo(orbita={"R": 3.0, "centro": [0.0, 0.0, 0], "theta_inicio": 1.1, "theta_vel": 0.45}),
                "anotacoes": [{"classe": "grav", "texto": "receptores sentem a invasora", "direcao": "gravidade",
                               "extra": 0.5, "dy": -24, "t_in": 0.7, "t_out": 4.6}]},
               rodape="reconhecimento por receptores · NCBI"),
        cena3d("engole_3d", "ciclo2", "grande_pergunta", "F", "rasante", "O que ele consegue engolir?",
               {"overlay": {"modo": "limpo"},
                "universo": universo(orbita={"R": 3.3, "centro": [0.5, -0.4, 0], "theta_inicio": 2.4, "theta_vel": -0.35})},
               rodape="fagocitose: partículas > 0,5 µm · StatPearls/NCBI",
               numeros_animados=[{"rotulo": "ALVO MÍNIMO DA FAGOCITOSE", "valor": 0.5, "sufixo": " µm+", "casas": 1,
                                  "t_inicio": 1.8, "t_fim": 4.0}]),
        cena3d("final_3d", "ciclo2", "drible", "G", "aberto", "Engolida inteira",
               {"overlay": {"modo": "banner", "banner_t_inicio": 2.8},
                "universo": universo(orbita={"R": 3.1, "centro": [-0.5, -0.3, 0], "theta_inicio": 0.5, "theta_vel": -0.4})},
               textos={"tarja": "CANAL 2 · MICROSCÓPIO", "rodape": "fagossomo + lisossomo · NCBI",
                       "final": "engolida inteira, digerida por dentro.",
                       "final_html": "engolida inteira, <span class=\"amarelo\">digerida por dentro.</span>",
                       "banner_t_inicio": 2.8},
               expectativa_A="Engolir é o fim da história: a bactéria só fica presa lá dentro.",
               subversao_B="A bolha que a engoliu se funde a sacos de enzimas — e a bactéria é digerida por dentro."),
        cena3d("aberto_3d", "ciclo2", "novo_gancho", "H", "close", "Um glóbulo só?",
               {"movimento_camera": "orbital_focus",
                "overlay": {"modo": "legenda", "legenda_janela": [0.4, None, 0.35]},
                "universo": universo(orbita={"R": 3.0, "centro": [0.4, -0.3, 0], "theta_inicio": 1.9, "theta_vel": -0.45})},
               chamada="Quantos invasores um glóbulo só aguenta? Comenta aí."),
    ],
    "narracao": [
        {"id": "g1", "cena_id": "gancho_h3", "texto": "Uma bactéria invadiu o seu sangue. Agora.", "arquivo": "audio/g1.mp3"},
        {"id": "g2", "cena_id": "pergunta_3d", "texto": "Quem vai caçar ela — antes que ela se multiplique?", "arquivo": "audio/g2.mp3"},
        {"id": "d1", "cena_id": "drible_h3", "texto": "Ela não recebe veneno. O glóbulo abraça a bactéria inteira — e a engole viva.", "arquivo": "audio/d1.mp3"},
        {"id": "c1", "cena_id": "tamanho_3d", "texto": "O caçador é um glóbulo branco de 21 micrômetros. Mas como ele engole algo inteiro?", "arquivo": "audio/c1.mp3"},
        {"id": "m1", "cena_id": "parede_3d", "texto": "Para a bactéria, a parede da célula está avançando sobre ela.", "arquivo": "audio/m1.mp3"},
        {"id": "v1", "cena_id": "engole_3d", "texto": "Ele só engole partículas maiores que meio micrômetro. E depois de engolir?", "arquivo": "audio/v1.mp3"},
        {"id": "f1", "cena_id": "final_3d", "texto": "A bolha que engoliu ela se funde a enzimas — e a bactéria é digerida por dentro.", "arquivo": "audio/f1.mp3"},
        {"id": "f2", "cena_id": "aberto_3d", "texto": "E quantos invasores um glóbulo só consegue engolir? Conta aí.", "arquivo": "audio/f2.mp3"},
    ],
    "musica": {"arquivo": "audio/musica.wav", "volume": 0.16, "duracao_s": 0},
}
(EP / "roteiro.json").write_text(json.dumps(rot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("roteiro gerado:", EP / "roteiro.json")
