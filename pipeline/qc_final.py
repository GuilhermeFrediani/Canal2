# -*- coding: utf-8 -*-
"""Conferencia tecnica do final.mp4 de um episodio (ffprobe + volumedetect + SHA256).

Uso:
    py pipeline/qc_final.py --episodio ep001_por_que_a_lua_nao_cai [--arquivo CAMINHO] [--sem-gravar]

Compara o arquivo com o esperado pelo roteiro.json + config/canal.json (resolucao, fps, codecs,
numero de frames, duracao) e mede volume medio/pico do audio. Grava <episodio>/qc_final.json
(salvo com --sem-gravar) e retorna codigo 0 se todos os checks passarem, 1 caso contrario.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import carregar_config, escrever_json, ler_json, resolver_episodio

FF = shutil.which("ffmpeg") or "ffmpeg"
FP = shutil.which("ffprobe") or "ffprobe"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest().upper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--arquivo", default=None)
    ap.add_argument("--sem-gravar", action="store_true")
    args = ap.parse_args()

    cfg = carregar_config()
    vcfg = cfg["video"]
    ep = resolver_episodio(args.episodio)
    roteiro = ler_json(ep / "roteiro.json")
    arquivo = Path(args.arquivo).resolve() if args.arquivo else (ep / "final.mp4")
    if not arquivo.exists():
        raise SystemExit(f"ERRO: arquivo nao encontrado: {arquivo}")

    W, H, FPS = int(vcfg["largura"]), int(vcfg["altura"]), int(vcfg["fps"])
    esperado_frames = 0
    for c in roteiro["cenas"]:
        if c.get("tipo") == "3d":
            if int(c.get("fps", FPS)) != FPS:
                raise SystemExit(f"ERRO: cena 3d {c.get('shot')} com fps != {FPS}")
            esperado_frames += int(c["frames"])
        elif c.get("tipo") == "h3":
            esperado_frames += int(round(float(c["duracao_s"]) * FPS))
    esperado_dur = esperado_frames / float(FPS)

    info = json.loads(subprocess.run(
        [FP, "-v", "error", "-show_entries",
         "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,"
         "sample_rate,channels,pix_fmt,profile,duration",
         "-of", "json", str(arquivo)], capture_output=True, text=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den) if float(den) else 0.0
    frames = int(v.get("nb_frames") or 0)
    dur_video = round(float(v.get("duration") or 0), 3)
    dur_container = round(float(info["format"]["duration"]), 3)
    tamanho_mb = round(int(info["format"]["size"]) / 1e6, 2)

    vol = subprocess.run([FF, "-hide_banner", "-i", str(arquivo), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    mean_db = re.search(r"mean_volume:\s*(-?[0-9.]+) dB", vol)
    max_db = re.search(r"max_volume:\s*(-?[0-9.]+) dB", vol)

    checks = {
        "resolucao": [v.get("width"), v.get("height")] == [W, H],
        "fps": abs(fps - FPS) < 0.01,
        "codec_video_h264": v.get("codec_name") == "h264",
        "pix_fmt_yuv420p": v.get("pix_fmt") == vcfg.get("pix_fmt", "yuv420p"),
        # o mux com -shortest pode remover 1 quadro no limite (ex.: 601 -> 600 no ep001)
        "frames": abs(frames - esperado_frames) <= 1,
        "duracao_video": abs(dur_video - esperado_dur) <= 0.05,
        "duracao_container": abs(dur_container - esperado_dur) <= 0.5,
        "audio_presente": a is not None,
        "codec_audio_aac": bool(a) and a.get("codec_name") == "aac",
        "audio_loudness_ok": bool(mean_db and max_db) and -30.0 <= float(mean_db.group(1)) <= -12.0 and float(max_db.group(1)) <= -0.5,
    }
    qc = {
        "arquivo": str(arquivo),
        "sha256": sha256(arquivo),
        "ok": all(checks.values()),
        "checks": checks,
        "esperado": {"largura": W, "altura": H, "fps": FPS, "frames": esperado_frames,
                     "tolerancia_frames": 1, "duracao_video_s": round(esperado_dur, 3)},
        "medido": {
            "largura": v.get("width"), "altura": v.get("height"), "fps": round(fps, 3), "frames": frames,
            "duracao_video_s": dur_video, "duracao_container_s": dur_container, "tamanho_mb": tamanho_mb,
            "video_codec": v.get("codec_name"), "video_profile": v.get("profile"), "pix_fmt": v.get("pix_fmt"),
            "audio_codec": a.get("codec_name") if a else None,
            "audio_sample_rate": int(a.get("sample_rate", 0)) if a else None,
            "audio_channels": a.get("channels") if a else None,
            "audio_mean_db": float(mean_db.group(1)) if mean_db else None,
            "audio_max_db": float(max_db.group(1)) if max_db else None,
            "bit_rate_kbps": round(int(info["format"].get("bit_rate", 0)) / 1000.0, 1),
        },
    }
    if not args.sem_gravar:
        escrever_json(ep / "qc_final.json", qc)
    print(json.dumps(qc, ensure_ascii=False, indent=2))
    print("QC:", "OK" if qc["ok"] else "FALHOU")
    return 0 if qc["ok"] else 1


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
