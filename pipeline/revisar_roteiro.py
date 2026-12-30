# -*- coding: utf-8 -*-
"""Revisão editorial automática do roteiro (Passo 4): anti-loop visual, orçamento de cards e de H3.

Uso:
    py pipeline/revisar_roteiro.py --episodio ep002 [--estrito] [--json SAIDA]

Regras (problemas = erro; avisos = recomendação):
  ERRO   primeira cena não é H3 (o gancho precisa abrir com o melhor clipe nos primeiros 5 s);
  ERRO   cards sobrepostos na mesma cena (regra de ouro: no máximo 1 número grande por vez);
  ERRO   plano 3D contínuo >20 s (cortes rápidos: dureza alvo de 3–6 s por plano);
  AVISO  3+ cenas 3D seguidas do mesmo motor.tipo ("orbita" é o padrão quando ausente) — loop visual;
  AVISO  3+ cenas 3D seguidas com o mesmo motor.angulo (varie aberto/close/rasante/primeira_pessoa);
  AVISO  cena 3D com motor.tipo ausente (escolha o tipo explicitamente: orbita|superficie|descida);
  AVISO  plano 3D >8 s (considere cortar para outro ângulo ou intercalar um H3 de 2–4 s);
  AVISO  cena 3D longa (>45 s) com poucos eventos visuais (cards+anotações < duração/30 s);
  AVISO  mais de 1 card na mesma cena, card visível por >8 s, ou card fora do intervalo das falas da cena
         (o dado só aparece quando a narração fala dele);
  AVISO  participação de H3 < 8% da duração total, ou nenhum H3 fora do gancho;
  AVISO  bloco (gancho/contexto/mecanismo/virada/conclusao) sem nenhuma cena não-"orbita" e sem H3.
Storytelling (Loop de 4 Passos — campos por cena: passo_storytelling, expectativa_A, subversao_B,
tempo_max_cena_segundos):
  AVISO  cena sem passo_storytelling, ou sequência fora do ciclo
         o_que_esta_em_jogo -> grande_pergunta -> drible -> novo_gancho -> (recomeça);
  AVISO  cena "drible" sem expectativa_A/subversao_B preenchidos;
  AVISO  cena H3 cujo passo não é "o_que_esta_em_jogo" nem "drible" (H3 = choque visual nesses dois);
  AVISO  duração real da cena acima de tempo_max_cena_segundos + 2 s.

Sem --estrito, avisos não reprovam (exit 0). Com --estrito, qualquer aviso reprova (exit 1).
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from canal_comum import resolver_episodio, ler_json, escrever_json

TIPOS_CONHECIDOS = ("orbita", "superficie", "descida")


def tipo_cena(c):
    return str((c.get("motor") or {}).get("tipo") or "orbita")


def revisar(rot):
    problemas, avisos = [], []
    cenas = rot.get("cenas") or []
    total = float(rot.get("duracao_final_s") or 0) or sum(float(c.get("duracao_s") or 0) for c in cenas)
    h3_total = sum(float(c.get("duracao_s") or 0) for c in cenas if c.get("tipo") == "h3")
    n_h3 = sum(1 for c in cenas if c.get("tipo") == "h3")

    if cenas and cenas[0].get("tipo") != "h3":
        problemas.append(f"primeira cena '{cenas[0].get('id')}' não é H3 — o gancho deve abrir com o melhor clipe H3")
    if total > 0 and h3_total / total < 0.08:
        avisos.append(f"H3 cobre só {100 * h3_total / total:.1f}% do vídeo ({h3_total:.0f}/{total:.0f} s) — "
                      "momentos narrados como evento/lugar (ex.: descida à Lua) merecem clipe H3")
    if n_h3 <= 1:
        avisos.append(f"apenas {n_h3} clipe(s) H3 — use 1 no gancho + 1–2 na virada (e nos picos visuais da narrativa)")

    # anti-loop: sequências do mesmo cenário+ângulo 3D (mesma órbita em ângulos diferentes NÃO é loop —
    # o plano parado é que é; a chave é (tipo, angulo))
    def chave_visual(c):
        return f"{tipo_cena(c)}/{str((c.get('motor') or {}).get('angulo') or 'aberto')}"
    seq = []
    for c in cenas:
        if c.get("tipo") == "3d":
            seq.append((c.get("id"), chave_visual(c)))
        else:
            if len(seq) >= 3 and len({t for _, t in seq[-3:]}) == 1:
                avisos.append(f"loop visual no trecho {[s[0] for s in seq[-3:]]} (3 cenas '{seq[-1][1]}' seguidas)")
            seq = []
    if len(seq) >= 3 and len({t for _, t in seq[-3:]}) == 1:
        avisos.append(f"loop visual no trecho {[s[0] for s in seq[-3:]]} (3 cenas '{seq[-1][1]}' seguidas)")

    # anti-loop de ângulo: sequências do mesmo motor.angulo em cenas 3D (H3 quebra a sequência)
    seq_ang = []
    for c in cenas:
        if c.get("tipo") == "3d":
            seq_ang.append((c.get("id"), str((c.get("motor") or {}).get("angulo") or "aberto")))
        else:
            if len(seq_ang) >= 3 and len({t for _, t in seq_ang[-3:]}) == 1:
                avisos.append(f"ângulo repetido no trecho {[s[0] for s in seq_ang[-3:]]} ('{seq_ang[-1][1]}' 3×) — alterne aberto/close/rasante/primeira_pessoa")
            seq_ang = []
    if len(seq_ang) >= 3 and len({t for _, t in seq_ang[-3:]}) == 1:
        avisos.append(f"ângulo repetido no trecho {[s[0] for s in seq_ang[-3:]]} ('{seq_ang[-1][1]}' 3×) — alterne aberto/close/rasante/primeira_pessoa")

    falas_por_cena = {}
    for n in rot.get("narracao") or []:
        if n.get("cena_id") and n.get("inicio_s") is not None and n.get("duracao_s"):
            falas_por_cena.setdefault(n["cena_id"], []).append(
                (float(n["inicio_s"]), float(n["inicio_s"]) + float(n["duracao_s"]), n.get("id")))

    por_bloco = {}
    for c in cenas:
        bloco = c.get("bloco")
        if bloco:
            por_bloco.setdefault(bloco, []).append(c)

    for c in cenas:
        cid = c.get("id")
        if c.get("tipo") != "3d":
            continue
        dur = float(c.get("duracao_s") or 0)
        motor = c.get("motor") or {}
        tipo = tipo_cena(c)
        if tipo not in TIPOS_CONHECIDOS:
            problemas.append(f"cena '{cid}': motor.tipo '{tipo}' desconhecido (use {', '.join(TIPOS_CONHECIDOS)})")
        if not motor.get("tipo"):
            avisos.append(f"cena '{cid}': motor.tipo ausente (assume 'orbita') — escolha o tipo explicitamente para variar o visual")
        cards = c.get("numeros_animados") or []
        anots = motor.get("anotacoes") or []
        eventos = len(cards) + len(anots)
        if dur > 45 and eventos < dur / 30.0:
            avisos.append(f"cena '{cid}' longa ({dur:.0f} s, tipo '{tipo}') com só {eventos} evento(s) visual(is) — "
                          "encurte, divida a cena ou troque parte para outro tipo/H3")
        if dur > 20:
            problemas.append(f"cena '{cid}': plano contínuo de {dur:.0f} s — corte em planos de 3–6 s (outro ângulo ou H3 de 2–4 s)")
        elif dur > 8:
            avisos.append(f"cena '{cid}': plano de {dur:.0f} s — considere cortar para outro ângulo/H3 no meio")
        if len(cards) > 1:
            avisos.append(f"cena '{cid}' tem {len(cards)} cards — regra de ouro: 1 dado em destaque por vez (máx. 1 por cena)")
        falas_cena = falas_por_cena.get(cid) or []
        ini_cena = float(c.get("inicio_s") or 0)
        for i, a in enumerate(cards):
            janela = float(a.get("t_fim") or 0) - float(a.get("t_inicio") or 0)
            if janela > 8:
                avisos.append(f"cena '{cid}' card {i + 1} visível por {janela:.1f} s — encurte para ≤8 s")
            ci, cf = ini_cena + float(a.get("t_inicio") or 0), ini_cena + float(a.get("t_fim") or 0)
            if falas_cena and not any(ci < f1 and cf > f0 for f0, f1, _ in falas_cena):
                avisos.append(f"cena '{cid}' card {i + 1} ({a.get('rotulo')}) não coincide com nenhuma fala da cena — o dado só aparece quando a narração fala dele")
            for b in cards[i + 1:]:
                if float(b.get("t_inicio") or 0) < float(a.get("t_fim") or 0) and float(a.get("t_inicio") or 0) < float(b.get("t_fim") or 0):
                    problemas.append(f"cena '{cid}': cards sobrepostos ({a.get('rotulo')} × {b.get('rotulo')})")
                    break

    for bloco, cs in por_bloco.items():
        c3d = [c for c in cs if c.get("tipo") == "3d"]
        if len(c3d) >= 3 and all(tipo_cena(c) == "orbita" and str((c.get("motor") or {}).get("angulo") or "aberto") == "aberto" for c in c3d):
            avisos.append(f"bloco '{bloco}' só com cenas 'orbita/aberto' — varie ângulo/tipo ou intercale um H3")

    # Loop de 4 Passos: sequência cíclica dos campos passo_storytelling
    CICLO = ["o_que_esta_em_jogo", "grande_pergunta", "drible", "novo_gancho"]
    idx = 0
    for c in cenas:
        passo = c.get("passo_storytelling")
        cid = c.get("id")
        if not passo:
            avisos.append(f"cena '{cid}': sem passo_storytelling (use o Loop de 4 Passos: {', '.join(CICLO)})")
            continue
        if passo not in CICLO:
            avisos.append(f"cena '{cid}': passo_storytelling inválido '{passo}'")
            continue
        if passo != CICLO[idx]:
            avisos.append(f"cena '{cid}': passo '{passo}' fora de ordem (esperado '{CICLO[idx]}' no Loop de 4 Passos)")
            idx = (CICLO.index(passo) + 1) % 4
        else:
            idx = (idx + 1) % 4
        if passo == "drible" and not (c.get("expectativa_A") and c.get("subversao_B")):
            avisos.append(f"cena '{cid}': 'drible' sem expectativa_A/subversao_B preenchidos")
        if c.get("tipo") == "h3" and passo not in ("o_que_esta_em_jogo", "drible"):
            avisos.append(f"cena H3 '{cid}' está como '{passo}' — H3 sincroniza nos choques: 'o_que_esta_em_jogo' e 'drible'")
        tmax = c.get("tempo_max_cena_segundos")
        if tmax is not None and float(c.get("duracao_s") or 0) > float(tmax) + 2:
            avisos.append(f"cena '{cid}': {float(c.get('duracao_s') or 0):.1f} s acima do tempo_max_cena_segundos ({tmax} s + 2 s de tolerância)")

    return {
        "roteiro": rot.get("titulo"),
        "duracao_total_s": round(total, 3),
        "h3_total_s": round(h3_total, 3),
        "h3_participacao_pct": round(100 * h3_total / total, 2) if total else 0,
        "tipos_por_cena": {c.get("id"): (tipo_cena(c) if c.get("tipo") == "3d" else "h3") for c in cenas},
        "problemas": problemas,
        "avisos": avisos,
        "ok": not problemas,
    }


def main():
    ap = argparse.ArgumentParser(description="Revisão anti-loop/cards/H3 do roteiro de um episódio")
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--estrito", action="store_true", help="avisos também reprovam (exit 1)")
    ap.add_argument("--json", default=None, help="grava o relatório JSON neste caminho")
    args = ap.parse_args()
    ep = resolver_episodio(args.episodio)
    rot = ler_json(ep / "roteiro.json")
    rel = revisar(rot)
    rel["arquivo"] = str(ep / "roteiro.json")
    print(f"episódio: {ep.name} | duração {rel['duracao_total_s']} s | H3 {rel['h3_total_s']} s ({rel['h3_participacao_pct']}%)")
    print("tipos:", ", ".join(f"{k}={v}" for k, v in rel["tipos_por_cena"].items()))
    for p in rel["problemas"]:
        print(f"  ERRO  {p}")
    for a in rel["avisos"]:
        print(f"  AVISO {a}")
    print("REVISÃO:", "OK" if rel["ok"] and not (args.estrito and rel["avisos"]) else "REPROVADA")
    if args.json:
        escrever_json(pathlib.Path(args.json), rel)
    if rel["problemas"] or (args.estrito and rel["avisos"]):
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
