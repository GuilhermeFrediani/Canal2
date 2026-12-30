# -*- coding: utf-8 -*-
"""Consolida os tempos medidos de um episodio em <episodio>/tempos.json e imprime o JSON.

Uso:
    py pipeline/consolidar_tempos.py --episodio ep001_por_que_a_lua_nao_cai

Le: tempos_audio.json, tempos_3d.json, tempos_montagem.json, clipes_h3/*wallclock*.txt,
clipes_h3/*summary.json e o primeiro MP4 de clipes_h3. Tambem estima os tempos de parede
a partir do mtime dos arquivos (so faz sentido logo apos uma execucao real).
"""
import argparse
import csv
import json
import pathlib
import re
import subprocess
import sys
from datetime import datetime

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import carregar_config, escrever_json, ler_json, resolver_episodio

FP = "ffprobe"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--saida", default=None, help="JSON de saida (padrao: <episodio>/tempos.json)")
    args = ap.parse_args()
    carregar_config()
    BASE = resolver_episodio(args.episodio)
    R = ler_json(BASE / "roteiro.json")
    out = {}

    # audio
    ta = ler_json(BASE / "tempos_audio.json")
    out["audio"] = ta

    # 3D (aceita qualquer conjunto de shots: A, B, C, ...)
    t3 = ler_json(BASE / "tempos_3d.json")
    cena3d = {}
    for k, v in t3.items():
        if k == "total_segundos" or k.startswith("_") or not isinstance(v, dict) or "frames" not in v:
            continue
        cena3d[f"frames_{k}"] = v.get("frames")
        cena3d[f"segundos_{k}"] = v.get("segundos")
    cena3d["total_segundos"] = t3.get("total_segundos")
    out["cena_3d"] = cena3d

    # H3 (opcional: episodio sem clipes_h3 registrados nao quebra a consolidacao)
    h3dir = BASE / "clipes_h3"
    wc_path = next(iter(sorted(h3dir.glob("*wallclock*.txt"))), None) if h3dir.exists() else None
    summ_path = next(iter(sorted(h3dir.glob("*summary.json"))), None) if h3dir.exists() else None
    mp4s = sorted(h3dir.glob("*.mp4")) if h3dir.exists() else []
    if wc_path is not None:
        wc = wc_path.read_text(encoding="utf-8", errors="replace")
        wclock = float(re.search(r"wallclock_s=([0-9.]+)", wc).group(1))
        ini = re.search(r"inicio=([0-9:]+)", wc).group(1)
        fim = re.search(r"fim=([0-9:]+)", wc).group(1)
        summ = ler_json(summ_path) if summ_path else {}
        mem_path = h3dir / f"{summ.get('tag', '')}_mem.csv" if summ.get("tag") else None
        mem = list(csv.DictReader(mem_path.open(encoding="utf-8", errors="replace"))) if mem_path and mem_path.exists() else []
        h3 = {"wallclock_s": wclock, "efetivo_submit_ate_mp4_s": summ.get("elapsed_submit_to_done_s"),
              "total_processo_s": summ.get("elapsed_total_s"), "inicio": ini, "fim": fim,
              "vram_reservada_max_mb": max(float(r["mem_reserved_mb"]) for r in mem) if mem else None,
              "frames_gerados": None, "duracao_gerada_s": None}
        if mp4s:
            fp = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration:stream=nb_frames,codec_type",
                                 "-of", "json", str(mp4s[0])], capture_output=True, text=True).stdout
            inf = json.loads(fp)
            h3["duracao_gerada_s"] = round(float(inf["format"]["duration"]), 3)
            for s in inf["streams"]:
                if s.get("codec_type") == "video":
                    h3["frames_gerados"] = int(s.get("nb_frames", 0))
        if len(mp4s) > 1:  # no caso de 1 clipe (piloto) a saida fica identica a original, sem chave extra
            # varios clipes: agregar TODOS os <tag>_summary.json (gerar_h3 grava um wallclock por
            # execucao, sobrescrevendo o anterior; os summaries sao o registro por clipe)
            sums = []
            for sp in sorted(h3dir.glob("*summary.json")):
                try:
                    sums.append(ler_json(sp))
                except Exception:
                    pass
            ok = [s for s in sums if s.get("success")]
            if ok:
                h3["efetivo_submit_ate_mp4_s"] = round(sum(float(s.get("elapsed_submit_to_done_s") or 0) for s in ok), 1)
                h3["total_processo_s"] = round(sum(float(s.get("elapsed_total_s") or 0) for s in ok), 1)
                h3["wallclock_s"] = h3["total_processo_s"]
                wclock = h3["wallclock_s"]
                vrams = []
                for s in ok:
                    mp = h3dir / f"{s.get('tag', '')}_mem.csv"
                    if mp.exists():
                        vrams += [float(r["mem_reserved_mb"]) for r in
                                  csv.DictReader(mp.open(encoding="utf-8", errors="replace")) if r.get("mem_reserved_mb")]
                if vrams:
                    h3["vram_reservada_max_mb"] = max(vrams)
                h3["n_clipes_ok"] = len(ok)
            h3["nota"] = (f"{len(mp4s)} clipes em clipes_h3; tempos agregados dos {len(ok)} summaries com sucesso "
                          "(wallclock_s = soma de elapsed_total_s); frames/duracao abaixo sao do primeiro clipe")
    else:
        wclock, ini, fim = 0.0, None, None
        h3 = {"wallclock_s": 0.0, "nota": "sem clipes_h3/*wallclock*.txt neste episodio (H3 nao registrado ou nao usado)"}
    out["h3"] = h3

    # montagem
    tm = ler_json(BASE / "tempos_montagem.json")
    out["montagem"] = tm

    # parede: audio comecou ~ tts_s antes do primeiro mp3 existir
    p_audio = BASE / R["narracao"][0]["arquivo"]
    t_final = BASE / "final.mp4"

    def mtime(p):
        return datetime.fromtimestamp(p.stat().st_mtime)

    audio_ini = mtime(p_audio).timestamp() - ta["tts_s"]
    fim_ts = mtime(t_final).timestamp()
    h3_ini_ts = (mtime(mp4s[0]).timestamp() - wclock) if (mp4s and wc_path is not None) else None
    soma_etapas = ta["total_s"] + (t3.get("total_segundos") or 0) + wclock + tm.get("etapas_soma_s", 0)
    out["parede"] = {
        "audio_inicio_aprox": datetime.fromtimestamp(audio_ini).strftime("%H:%M:%S"),
        "h3_inicio": ini, "h3_fim": fim,
        "final_mp4_gravado": mtime(t_final).strftime("%H:%M:%S"),
        "audio_ate_final_s": round(fim_ts - audio_ini, 1),
        "h3_inicio_ate_final_s": round(fim_ts - h3_ini_ts, 1) if h3_ini_ts is not None else None,
        "soma_etapas_em_serie_s": round(soma_etapas, 1),
        "soma_etapas_em_serie_min": round(soma_etapas / 60, 1),
    }
    escrever_json(pathlib.Path(args.saida).resolve() if args.saida else (BASE / "tempos.json"), out)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
