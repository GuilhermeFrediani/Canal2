# -*- coding: utf-8 -*-
"""Monta o final.mp4 de um episodio (ffmpeg): cenas 3D + clipes H3 + narracao + musica.

Uso:
    py pipeline/montar_final.py --episodio ep001_por_que_a_lua_nao_cai [--saida CAMINHO]

Le <episodio>/roteiro.json (fonte da verdade) e as cenas em <episodio>/frames e <episodio>/clipes_h3.
Segmentos de video sao gerados na ordem de roteiro["cenas"]:
  - tipo "3d": frames/3d_<shot>_%04d.png, "frames" quadros a "fps";
  - tipo "h3": clipe indicado em "arquivo", convertido para fps/largura/altura do projeto e cortado
               em round(duracao_s * fps_final) quadros (audio nativo descartado).
Depois: concat (demuxer) + narracao posicionada em inicio_s + musica + mix + mux AAC numa unica
chamada ffmpeg. Grava tempos em <episodio>/tempos_montagem.json.
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import carregar_config, ler_json, resolver_episodio, escrever_json

FF = shutil.which("ffmpeg") or "ffmpeg"
FP = shutil.which("ffprobe") or "ffprobe"


def rodar(cmd, etapa, tempos):
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    dt = round(time.time() - t0, 2)
    if p.returncode != 0:
        print("ERRO", etapa, p.stderr[-1500:])
        raise SystemExit(1)
    tempos[etapa] = dt
    print(f"{etapa}: {dt}s")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--saida", default=None, help="arquivo de saida (padrao: <episodio>/final.mp4)")
    ap.add_argument("--saida-tempos", default=None, help="JSON de tempos (padrao: <episodio>/tempos_montagem.json)")
    ap.add_argument("--frames-dir", default=None, help="forca o uso de PNGs desta pasta para as cenas 3D")
    ap.add_argument("--clipes-3d-dir", default=None,
                    help="forca o uso dos MP4s desta pasta (padrao: <episodio>/clipes_3d se existir; senao frames/)")
    args = ap.parse_args()

    cfg = carregar_config()
    vcfg, acfg = cfg["video"], cfg["audio"]
    W, H, FPS = int(vcfg["largura"]), int(vcfg["altura"]), int(vcfg["fps"])
    VCODEC = ["-c:v", vcfg.get("codec", "libx264"), "-preset", vcfg.get("preset", "medium"),
              "-crf", str(vcfg.get("crf", 16)), "-pix_fmt", vcfg.get("pix_fmt", "yuv420p"), "-r", str(FPS)]

    BASE = resolver_episodio(args.episodio)
    FRAMES = pathlib.Path(args.frames_dir).resolve() if args.frames_dir else (BASE / "frames")
    CLIPES3D = (pathlib.Path(args.clipes_3d_dir).resolve() if args.clipes_3d_dir
                else (None if args.frames_dir else (BASE / "clipes_3d")))
    ROT = ler_json(BASE / "roteiro.json")
    FINAL = pathlib.Path(args.saida).resolve() if args.saida else (BASE / "final.mp4")
    FINAL.parent.mkdir(parents=True, exist_ok=True)
    tempos = {}
    TMP = pathlib.Path(tempfile.mkdtemp(prefix="canal2_montagem_"))

    try:
        # 1) um segmento de video por cena, na ordem do roteiro
        cenas = ROT["cenas"]
        n_h3_total = sum(1 for c in cenas if c.get("tipo") == "h3")
        segmentos = []
        for idx, c in enumerate(cenas):
            tipo = c.get("tipo")
            if tipo == "3d":
                shot = c["shot"]
                n = int(c["frames"])
                fps_cena = int(c.get("fps", FPS))
                if fps_cena != FPS:
                    raise SystemExit(f"ERRO: cena 3d '{shot}' com fps {fps_cena} != fps final {FPS} (ainda nao suportado)")
                mp4 = (CLIPES3D / f"3d_{shot}.mp4") if CLIPES3D is not None else None
                if mp4 is not None and mp4.exists():
                    # caminho rapido: MP4 ja renderizado direto pelo render_frames.py (pipe ffmpeg)
                    inf = json.loads(subprocess.run(
                        [FP, "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=nb_frames,width,height,avg_frame_rate,codec_name,pix_fmt", "-of", "json", str(mp4)],
                        capture_output=True, text=True).stdout)
                    s = inf["streams"][0]
                    if [s.get("width"), s.get("height")] != [W, H] or s.get("codec_name") != "h264" \
                            or s.get("pix_fmt") != vcfg.get("pix_fmt", "yuv420p") or int(s.get("nb_frames", 0)) != n:
                        raise SystemExit(f"ERRO: clipe 3D invalido {mp4}: {s} (esperado {W}x{H} h264 "
                                         f"{vcfg.get('pix_fmt', 'yuv420p')} {n} quadros)")
                    segmentos.append((mp4, n))
                    tempos[f"fonte_{shot}"] = "clipes_3d"
                    print(f"seg_{shot}: usando {mp4.name} ({n} quadros, sem reencode)")
                else:
                    if CLIPES3D is not None and args.clipes_3d_dir:
                        raise SystemExit(f"ERRO: clipe 3D ausente: {mp4} (rode render_frames.py --modo video)")
                    seg = TMP / f"seg_{shot}.mp4"
                    rodar([FF, "-v", "error", "-y", "-framerate", str(fps_cena), "-start_number", "0",
                           "-i", str(FRAMES / f"3d_{shot}_%04d.png"), "-frames:v", str(n), *VCODEC, str(seg)],
                          f"seg_{shot}", tempos)
                    segmentos.append((seg, n))
                    tempos[f"fonte_{shot}"] = "frames_png"
            elif tipo == "h3":
                clipe = BASE / c["arquivo"]
                if not clipe.exists():
                    raise SystemExit(f"ERRO: clipe H3 ausente: {clipe}")
                key = "seg_h3" if n_h3_total == 1 else f"seg_h3_{idx}"
                seg = TMP / f"{key}.mp4"
                n = int(round(float(c["duracao_s"]) * FPS))
                vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,trim=end_frame={n},setpts=PTS-STARTPTS"
                rodar([FF, "-v", "error", "-y", "-i", str(clipe), "-an", "-vf", vf, *VCODEC, str(seg)], key, tempos)
                segmentos.append((seg, n))
            else:
                raise SystemExit(f"ERRO: tipo de cena desconhecido: {tipo!r} (cena {c.get('id')})")

        # 2) concat (demuxer) + narracao em seus pontos + musica + mix + mux numa unica chamada ffmpeg
        lst = TMP / "lista.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'\n" for p, _ in segmentos), encoding="utf-8")
        entradas = ["-f", "concat", "-safe", "0", "-i", str(lst)]
        for n in ROT["narracao"]:
            entradas += ["-i", str(BASE / n["arquivo"])]
        entradas += ["-i", str(BASE / ROT["musica"]["arquivo"])]
        duracao_video = sum(n for _, n in segmentos) / float(FPS)

        partes, rotulos = [], []
        sr = int(acfg.get("taxa_amostragem", 44100))
        vol_narr = float(acfg.get("volume_narracao", 1.18))
        for i, n in enumerate(ROT["narracao"], start=1):
            atraso = int(round(float(n["inicio_s"]) * 1000))
            partes.append(f"[{i}:a]aresample={sr},aformat=channel_layouts=stereo,adelay={atraso}|{atraso},volume={vol_narr}[n{i}]")
            rotulos.append(f"[n{i}]")
        mus_idx = len(ROT["narracao"]) + 1
        vol_mus = float(ROT["musica"].get("volume", acfg.get("volume_musica", 0.16)))
        partes.append(f"[{mus_idx}:a]aresample={sr},aformat=channel_layouts=stereo,volume={vol_mus},"
                      f"atrim=0:{duracao_video:.3f},afade=t=in:st=0:d=0.4,afade=t=out:st={duracao_video - 0.8:.3f}:d=0.8[mus]")
        rotulos.append("[mus]")
        limiter = float(acfg.get("limiter", 0.95))
        filtro = (";".join(partes) +
                  f";{''.join(rotulos)}amix=inputs={len(rotulos)}:normalize=0:duration=longest,"
                  f"alimiter=limit={limiter},atrim=0:{duracao_video:.3f},asetpts=PTS-STARTPTS[aout]")
        # Sem "-shortest": o audio ja sai cortado em duracao_video (atrim no filtro) e o video
        # concatenado soma exatamente duracao_video; com "-shortest" o ffmpeg descartava os
        # ultimos quadros de video no fim do mux (ep001: 601->600; ep002: 10288->10286).
        rodar([FF, "-v", "error", "-y", *entradas, "-filter_complex", filtro, "-map", "0:v:0", "-map", "[aout]",
               "-c:v", "copy", "-c:a", "aac", "-b:a", str(acfg.get("bitrate_aac", "192k")), "-ar", str(sr),
               "-movflags", "+faststart", str(FINAL)], "concat_audio_mux", tempos)
        if not FINAL.exists() or FINAL.stat().st_size < 1_000_000:
            raise SystemExit("ERRO: final.mp4 ausente ou vazio")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)

    # 3) conferencia
    info = subprocess.run(
        [FP, "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames",
         "-of", "json", str(FINAL)], capture_output=True, text=True).stdout
    inf = json.loads(info)
    tempos["duracao_final_s"] = round(float(inf["format"]["duration"]), 3)
    tempos["tamanho_final_mb"] = round(int(inf["format"]["size"]) / 1e6, 2)
    tempos["etapas_soma_s"] = round(sum(v for k, v in tempos.items()
                                        if isinstance(v, (int, float)) and k.startswith(("seg_", "concat_audio"))), 2)
    saida_tempos = pathlib.Path(args.saida_tempos).resolve() if args.saida_tempos else (BASE / "tempos_montagem.json")
    escrever_json(saida_tempos, tempos)
    print(json.dumps(tempos, indent=2))
    print("FINAL:", FINAL)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
