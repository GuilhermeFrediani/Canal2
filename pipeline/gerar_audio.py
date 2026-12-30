# -*- coding: utf-8 -*-
"""Gera a narracao (edge-tts) e a musica de fundo (numpy) de um episodio.

Uso:
    py pipeline/gerar_audio.py --episodio ep001_por_que_a_lua_nao_cai

Le <episodio>/roteiro.json, grava os MP3/WAV nos caminhos relativos indicados no proprio
roteiro (audio/...), atualiza duracao_s de cada narracao e grava <episodio>/tempos_audio.json.
Voz e taxa padrao vem de config/canal.json (o roteiro pode sobrescrever por item).
Requer internet para o edge-tts e o pacote edge-tts instalado no Python usado.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time
import wave

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import carregar_config, escrever_json, ler_json, resolver_episodio
from timeline import aplicar_timeline


def dur(p):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
        capture_output=True, text=True,
    )
    return float(out.stdout.strip())


def sintetizar_musica(dest, dur_total, sr=44100, bpm=100.0):
    """Leito sintetizado deterministico: Am-F-C-G, pad + arpejo + baixo (mesmo do piloto)."""
    n = int(round(dur_total * sr))
    t = np.arange(n) / sr
    beat = 60.0 / bpm
    chords = [
        (220.00, 261.63, 329.63),  # Am
        (174.61, 220.00, 261.63),  # F
        (261.63, 329.63, 392.00),  # C
        (196.00, 246.94, 293.66),  # G
    ]
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)
    # pad: um acorde a cada 4 tempos (2.4 s)
    for k, st in enumerate(np.arange(0, dur_total, 4 * beat)):
        a, b, c = chords[k % 4]
        i0 = int(st * sr); i1 = min(n, int((st + 4 * beat) * sr))
        if i0 >= n:
            break
        tt = t[i0:i1] - st
        env = np.minimum(1.0, tt / 0.35) * np.minimum(1.0, (4 * beat - tt) / 0.45)
        env = np.clip(env, 0, 1)
        for f, pan in ((a, 0.35), (b, 0.5), (c, 0.65)):
            w = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)) * 0.055 * env
            L[i0:i1] += w * (1 - pan); R[i0:i1] += w * pan
    # arpejo: colcheias (0.3 s), timbre de pluck exponencial
    arp_idx = [0, 1, 2, 1, 0, 2, 1, 2]
    step = beat / 2
    for j, st in enumerate(np.arange(0, dur_total, step)):
        acorde = chords[int(st // (4 * beat)) % 4]
        f = acorde[arp_idx[j % len(arp_idx)]] * 2.0
        i0 = int(st * sr); i1 = min(n, i0 + int(0.38 * sr))
        tt = t[i0:i1] - st
        env = np.exp(-tt / 0.11) * 0.075
        w = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt) + 0.08 * np.sin(2 * np.pi * 3 * f * tt)) * env
        pan = 0.35 + 0.3 * ((j % 4) / 3)
        L[i0:i1] += w * (1 - pan); R[i0:i1] += w * pan
    # pulso suave de baixo nos tempos 1 e 3
    for j, st in enumerate(np.arange(0, dur_total, beat * 2)):
        base = chords[int(st // (4 * beat)) % 4][0] / 2.0
        i0 = int(st * sr); i1 = min(n, i0 + int(0.9 * sr))
        tt = t[i0:i1] - st
        env = np.exp(-tt / 0.30)
        w = np.sin(2 * np.pi * base * tt) * env * 0.10
        L[i0:i1] += w; R[i0:i1] += w
    # fade in/out geral
    fade = np.minimum(1.0, t / 0.5) * np.minimum(1.0, (dur_total - t) / 0.9)
    L *= np.clip(fade, 0, 1); R *= np.clip(fade, 0, 1)
    peak = max(np.abs(L).max(), np.abs(R).max())
    L = L / peak * 0.5; R = R / peak * 0.5
    pcm = np.empty(2 * n, dtype=np.int16)
    pcm[0::2] = (L * 32767).astype(np.int16); pcm[1::2] = (R * 32767).astype(np.int16)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    return n / sr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--sem-tts", action="store_true", help="nao sintetiza: so mede os MP3 existentes e atualiza duracao_s")
    ap.add_argument("--recalcular-timeline", action="store_true",
                    help="forca o recalculo da timeline pela narracao (mesmo se timeline.modo != 'narracao')")
    args = ap.parse_args()
    cfg = carregar_config()
    acfg = cfg["audio"]
    ep = resolver_episodio(args.episodio)
    rot_path = ep / "roteiro.json"
    r = ler_json(rot_path)

    t0 = time.time()
    for n in r["narracao"]:
        dest = ep / n["arquivo"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        if args.sem_tts:
            if not dest.exists():
                raise SystemExit(f"ERRO: --sem-tts mas o audio nao existe: {dest}")
        else:
            voz = n.get("voz") or acfg["voz"]
            rate = n.get("rate") or acfg["rate"]
            cmd = [sys.executable, "-X", "utf8", "-m", "edge_tts", "--voice", voz, f"--rate={rate}",
                   "--text", n["texto"], "--write-media", str(dest)]
            env = os.environ.copy()
            env["PYTHONUTF8"] = "1"  # o texto do roteiro tem acentos; sem isso o cp1252 corrompe
            r_tts = None
            for tentativa in range(3):  # edge-tts às vezes falha de rede; tenta 3x
                r_tts = subprocess.run(cmd, check=False, capture_output=True, env=env)
                if r_tts.returncode == 0:
                    break
                time.sleep(1.5 * (tentativa + 1))
            if r_tts.returncode != 0:
                raise SystemExit(f"ERRO: edge-tts falhou ({r_tts.returncode}) para {n['id']}: "
                                 f"{r_tts.stderr.decode('utf-8', 'replace')[:300]}")
        n["duracao_s"] = round(dur(dest), 3)
        print(f"{n['id']}: {n['duracao_s']} s {'(medido)' if args.sem_tts else '-> ' + str(dest.relative_to(ep))}")
    t_tts = time.time() - t0

    # ---- timeline guiada pela narracao (modo automatico; manual no piloto ep001)
    tl_res = aplicar_timeline(r, ep, cfg, forcar=args.recalcular_timeline)
    if tl_res is not None:
        escrever_json(ep / "timeline.json", tl_res)
        rot_path.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"timeline: {tl_res['duracao_total_s']} s | " +
              " | ".join(f"{c['id']} {c['duracao_s']:.2f}s" for c in tl_res["cenas"]))
    elif "timeline" in r and (r["timeline"] or {}).get("modo") == "manual":
        print("timeline: manual (tempos do roteiro preservados)")

    # ---- musica sintetizada (deterministica)
    t1 = time.time()
    sr = acfg.get("taxa_amostragem", 44100)
    dur_total = r["duracao_final_s"]
    mus = ep / r["musica"]["arquivo"]
    dur_mus = sintetizar_musica(mus, dur_total, sr=sr)
    t_mus = time.time() - t1
    print(f"musica: {dur_total} s ({dur_mus:.2f}) em {t_mus:.2f} s -> {mus.relative_to(ep)}")

    rot_path.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    escrever_json(ep / "tempos_audio.json", {
        "tts_s": round(t_tts, 2), "musica_s": round(t_mus, 2), "total_s": round(t_tts + t_mus, 2)})
    print(f"tempos_audio.json OK | total {t_tts + t_mus:.2f} s")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
