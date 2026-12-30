# -*- coding: utf-8 -*-
"""Timeline guiada pela duracao da narracao (Passo 2).

Uso como modulo:
    from timeline import aplicar_timeline
    resumo = aplicar_timeline(roteiro, episodio_dir, cfg)   # altera o roteiro em memoria

Uso como CLI (recalcula e grava <episodio>/roteiro.json + <episodio>/timeline.json):
    py pipeline/timeline.py --episodio MEU_EPISODIO

Como o roteiro deve estar (modo automatico):
    "timeline": {"modo": "narracao", "pre_roll_s": 0.25, "pos_roll_s": 0.8,
                 "pausa_entre_falas_s": 0.35, "duracao_min_3d_s": 4.0}
    "cenas": [
        {"id": "c1", "tipo": "3d", "shot": "A", ...},              # duracao vem das falas com cena_id="c1"
        {"id": "c2", "tipo": "h3", "arquivo": "...mp4", "duracao_s": 6.0, ...},  # duracao fixa
        {"id": "c3", "tipo": "3d", "shot": "B", "duracao_fixa_s": 8.0, ...}
    ]
    "narracao": [
        {"id": "n1", "cena_id": "c1", "texto": "...", "duracao_s": 5.2, ...},   # offset padrao = pre_roll_s
        {"id": "n2", "cena_id": "c1", "texto": "...", "duracao_s": 3.1, ...},
        {"id": "n3", "cena_id": "c3", "offset_s": 0.4, "texto": "...", ...}
    ]

Regras:
- Cena 3D: duracao = maior entre duracao_min_s (ou duracao_min_3d_s) e
  (offset da ultima fala + duracao da fala + pos_roll_s), arredondada PARA CIMA em quadros.
  Se a cena tiver "duracao_fixa_s", ela prevalece (e as falas precisam caber).
  Se nao houver fala na cena, e obrigatorio "duracao_fixa_s" (ou "duracao_min_s").
- Cena H3: duracao fixa ("duracao_s"; se ausente, usa a duracao do clipe via ffprobe).
  As falas precisam caber na duracao; o audio nativo do H3 nao e usado.
- Narracao sem "cena_id": todas precisam ter, ou o roteiro precisa ter exatamente uma cena 3D.
- "offset_s" do primeiro item de cada cena define o inicio dentro da cena (padrao: pre_roll_s para 3D,
  0.15 s para H3). "pausa_antes_s" no item sobrescreve pausa_entre_falas_s antes dele.
- modo "manual" (ou ausencia de "timeline"): nada e recalculado (o piloto ep001 usa tempos fixos aprovados).

Observacao: a timeline define os limites das cenas e o instante de cada fala. Dentro da cena, os tempos
dos cards/anotacoes (t_inicio, t_fim, banner_t_inicio etc.) continuam vindo do roteiro.
"""
import argparse
import json
import math
import pathlib
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import carregar_config, escrever_json, ler_json, resolver_episodio

PADRAO = {
    "pre_roll_s": 0.25,
    "pos_roll_s": 0.8,
    "pausa_entre_falas_s": 0.35,
    "duracao_min_3d_s": 4.0,
    "offset_h3_s": 0.15,
    "tolerancia_s": 0.02,
}


def _dur_clipe(ep, arquivo):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(pathlib.Path(ep) / arquivo)], capture_output=True, text=True)
    if out.returncode != 0 or not out.stdout.strip():
        raise SystemExit(f"ERRO: nao consegui medir a duracao do clipe H3: {arquivo}")
    return float(out.stdout.strip())


def aplicar_timeline(roteiro, ep, cfg=None, fps_final=None, forcar=False):
    """Recalcula inicio/fim/duracao/frames de cenas e narracao a partir das duracoes de audio.

    Retorna um dicionario de resumo; levanta SystemExit com mensagem clara se algo nao fecha.
    """
    tl = {**PADRAO, **(roteiro.get("timeline") or {})}
    if tl.get("modo", "manual") != "narracao" and not forcar:
        return None
    cfg = cfg or carregar_config()
    fps_final = int(fps_final or roteiro.get("fps_final") or cfg["video"]["fps"])
    cenas = roteiro["cenas"]
    narr = roteiro.get("narracao", [])
    ids_cenas = [c["id"] for c in cenas]
    if len(set(ids_cenas)) != len(ids_cenas):
        raise SystemExit("ERRO: ids de cena repetidos no roteiro")
    por_cena = {cid: [] for cid in ids_cenas}

    # atribuicao das falas as cenas
    if all(n.get("cena_id") for n in narr):
        for n in narr:
            if n["cena_id"] not in por_cena:
                raise SystemExit(f"ERRO: narracao {n.get('id')} aponta para cena inexistente: {n['cena_id']}")
            if n.get("duracao_s") is None:
                raise SystemExit(f"ERRO: narracao {n.get('id')} sem duracao_s (rode gerar_audio.py antes)")
            por_cena[n["cena_id"]].append(n)
    else:
        cenas_3d = [c for c in cenas if c.get("tipo") == "3d"]
        if any(n.get("cena_id") for n in narr) or len(cenas_3d) != 1:
            raise SystemExit("ERRO: informe 'cena_id' em cada item de narracao (ou use um episodio com uma unica cena 3D)")
        por_cena[cenas_3d[0]["id"]] = list(narr)

    # duracoes e offsets locais
    info = {}
    erros = []
    for c in cenas:
        cid, tipo = c["id"], c.get("tipo")
        falas = por_cena[cid]
        fps_cena = int(c.get("fps", fps_final)) if tipo == "3d" else fps_final
        offsets = []
        cursor = None
        for i, n in enumerate(falas):
            if cursor is None:
                off = float(n.get("offset_s", tl["offset_h3_s"] if tipo == "h3" else tl["pre_roll_s"]))
            else:
                pausa = float(n.get("pausa_antes_s", tl["pausa_entre_falas_s"]))
                off = cursor + pausa
            if n.get("offset_s") is not None and i > 0:
                off = float(n["offset_s"])
            offsets.append(off)
            cursor = off + float(n["duracao_s"])
        fim_falas = cursor  # offset da ultima + duracao; None se nao ha falas
        if tipo == "h3":
            if c.get("duracao_s") is not None:
                dur = float(c["duracao_s"])
            else:
                dur = _dur_clipe(ep, c["arquivo"])
                c["duracao_s"] = round(dur, 6)
            dur = round(dur, 6)
            frames = int(round(dur * fps_final))
            if fim_falas is not None and fim_falas > dur + float(tl["tolerancia_s"]):
                erros.append(f"cena H3 '{cid}': narracao termina em {fim_falas:.3f}s, alem da duracao {dur:.3f}s")
        elif tipo == "3d":
            if c.get("duracao_fixa_s") is not None:
                dur = float(c["duracao_fixa_s"])
            elif fim_falas is not None:
                minimo = float(c.get("duracao_min_s", tl["duracao_min_3d_s"]))
                pos = float(c.get("pos_roll_s", tl["pos_roll_s"]))
                dur = max(minimo, fim_falas + pos)
            elif c.get("duracao_min_s") is not None:
                dur = float(c["duracao_min_s"])
            else:
                erros.append(f"cena 3D '{cid}' sem narracao e sem duracao_fixa_s/duracao_min_s")
                dur = 0.0
            frames = int(math.ceil(dur * fps_cena - 1e-9))
            if frames < 1:
                erros.append(f"cena 3D '{cid}' ficou com duracao zero")
                frames = 1
            dur = frames / float(fps_cena)
            if fim_falas is not None and fim_falas > dur + float(tl["tolerancia_s"]):
                erros.append(f"cena 3D '{cid}': narracao termina em {fim_falas:.3f}s, alem da duracao fixa {dur:.3f}s")
        else:
            raise SystemExit(f"ERRO: tipo de cena desconhecido: {tipo!r} (cena {cid})")
        info[cid] = {"tipo": tipo, "falas": falas, "offsets": offsets, "dur": dur, "frames": frames, "fps": fps_cena}
    if erros:
        raise SystemExit("ERRO de timeline:\n  - " + "\n  - ".join(erros))

    # posicoes globais
    t = 0.0
    resumo_cenas = []
    for c in cenas:
        cid = c["id"]
        it = info[cid]
        dur = it["dur"] if it["tipo"] == "h3" else it["frames"] / float(it["fps"])
        c["inicio_s"] = round(t, 6)
        c["fim_s"] = round(t + dur, 6)
        c["duracao_s"] = round(dur, 6) if it["tipo"] == "h3" else dur
        if it["tipo"] == "3d":
            c["frames"] = it["frames"]
            c["fps"] = it["fps"]
        else:
            c["frames"] = it["frames"] if c.get("frames") is None else c.get("frames")
        for n, off in zip(it["falas"], it["offsets"]):
            n["offset_na_cena_s"] = round(off, 3)
            n["inicio_s"] = round(t + off, 3)
        resumo_cenas.append({"id": cid, "tipo": c["tipo"], "inicio_s": c["inicio_s"], "fim_s": c["fim_s"],
                             "duracao_s": c["duracao_s"], "frames_3d": c.get("frames") if c["tipo"] == "3d" else None,
                             "falas": [n["id"] for n in it["falas"]]})
        t += dur

    total = round(t, 6)
    roteiro["duracao_final_s"] = total
    if roteiro.get("musica") is not None:
        roteiro["musica"]["duracao_s"] = total
    resumo = {
        "modo": "narracao",
        "parametros": {k: tl[k] for k in ("pre_roll_s", "pos_roll_s", "pausa_entre_falas_s", "duracao_min_3d_s")},
        "duracao_total_s": round(total, 3),
        "total_frames_final": sum((c["frames"] if c["tipo"] == "3d" else int(round(c["duracao_s"] * fps_final))) for c in cenas),
        "cenas": resumo_cenas,
        "falas": [{"id": n["id"], "cena_id": n.get("cena_id"), "inicio_s": n["inicio_s"],
                   "fim_s": round(n["inicio_s"] + float(n["duracao_s"]), 3), "duracao_s": float(n["duracao_s"])}
                  for n in narr],
    }
    return resumo


def main():
    ap = argparse.ArgumentParser(description="Recalcula a timeline do roteiro a partir da duracao da narracao")
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--forcar", action="store_true", help="aplica mesmo se timeline.modo nao for 'narracao'")
    ap.add_argument("--sem-gravar", action="store_true")
    args = ap.parse_args()
    cfg = carregar_config()
    ep = resolver_episodio(args.episodio)
    r = ler_json(ep / "roteiro.json")
    res = aplicar_timeline(r, ep, cfg, forcar=args.forcar)
    if res is None:
        print("timeline: modo manual/ausente; nada foi alterado (use --forcar para recalcular).")
        return 0
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if not args.sem_gravar:
        escrever_json(ep / "roteiro.json", r)
        escrever_json(ep / "timeline.json", res)
        print(f"OK: roteiro.json e timeline.json atualizados | duracao total {res['duracao_total_s']} s")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
