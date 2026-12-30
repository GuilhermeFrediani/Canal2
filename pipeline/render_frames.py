# -*- coding: utf-8 -*-
"""Renderiza as cenas 3D cartoon de um episodio, quadro a quadro (tempo fixo), com Playwright + Chromium.

Modos:
  video (padrao) -> grava direto um MP4 por cena 3D em <episodio>/clipes_3d/3d_<shot>.mp4, enviando os
                    PNGs em memoria pelo stdin do ffmpeg (sem gravar centenas de arquivos no disco).
  frames          -> grava a sequencia de PNGs em <episodio>/frames/ (modo legado, para reproducao exata).
  --teste         -> apenas quadros de amostra em PNG (inspecao visual).

Uso:
    <python do WanGP> pipeline/render_frames.py --episodio ep001_por_que_a_lua_nao_cai [--shots A,B]
        [--modo video|frames] [--backend gpu|swiftshader] [--angle d3d11|gl|vulkan]

- Serve a raiz do Canal2 por HTTP local e abre /motor3d/index.html?roteiro=<caminho relativo do roteiro>.
- Backend padrao em config/canal.json -> motor3d.backend_padrao ("gpu": ANGLE/D3D11 com aceleracao real;
  "swiftshader": render por software, usado como referencia bit a bit do piloto).
- A captura usa Page.captureScreenshot (CDP) com optimizeForSpeed=true: PNG sem perda e bem mais rapido
  que page.screenshot(); o resultado nao depende da velocidade da maquina.
- Grava <episodio>/tempos_3d.json (ou --saida-tempos) com tempos, backend e renderer WebGL usado.
"""
import argparse
import base64
import functools
import http.server
import json
import os
import pathlib
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import RAIZ, carregar_config, ler_json, resolver_episodio

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # mensagem amigavel; o render roda no Python do WanGP
    sync_playwright = None


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def servir(porta):
    handler = functools.partial(Handler, directory=str(RAIZ))
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    try:
        srv = socketserver.ThreadingTCPServer(("127.0.0.1", porta), handler)
    except OSError:
        srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def args_chrome(m3d, backend, angle=None):
    base = [x for x in m3d.get("args_base", [
        "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1", "--disable-gpu-vsync",
    ])]
    if backend == "swiftshader":
        extra = list(m3d.get("args_swiftshader", ["--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                                  "--ignore-gpu-blocklist"]))
    else:
        ang = angle or m3d.get("gpu_angle", "d3d11")
        extra = list(m3d.get("args_gpu", []))
        if not extra:
            extra = ["--enable-gpu", "--enable-webgl", "--ignore-gpu-blocklist", "--use-gl=angle",
                     f"--use-angle={ang}", "--enable-gpu-rasterization", "--disable-software-rasterizer"]
        elif ang != m3d.get("gpu_angle", "d3d11"):
            extra = [f"--use-angle={ang}" if a.startswith("--use-angle=") else a for a in extra]
    return base + extra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--shots", default=None, help="lista separada por virgula; padrao: todas as cenas 3d do roteiro")
    ap.add_argument("--modo", choices=["video", "frames"], default=None,
                    help="video=direto para MP4 via pipe (padrao); frames=sequencia de PNGs")
    ap.add_argument("--backend", choices=["gpu", "swiftshader"], default=None,
                    help="gpu (padrao da config) ou swiftshader (referencia)")
    ap.add_argument("--angle", default=None, help="backend ANGLE quando --backend gpu (padrao: config; d3d11)")
    ap.add_argument("--teste", action="store_true", help="so quadros de amostra (sem gravar a sequencia)")
    ap.add_argument("--saida-teste", default=None, help="pasta dos PNGs de teste (padrao: <episodio>/frames/_teste)")
    ap.add_argument("--saida-frames", default=None, help="pasta dos PNGs da sequencia (implica --modo frames)")
    ap.add_argument("--saida-video-dir", default=None, help="pasta dos MP4s 3D (padrao: <episodio>/clipes_3d)")
    ap.add_argument("--saida-tempos", default=None, help="JSON de tempos (padrao: <episodio>/tempos_3d.json)")
    args = ap.parse_args()

    if sync_playwright is None:
        raise SystemExit("ERRO: Playwright nao encontrado neste Python. Rode com o Python do WanGP (config/canal.json -> h3.python_wangp).")

    cfg = carregar_config()
    m3d, vcfg = cfg["motor3d"], cfg["video"]
    ep = resolver_episodio(args.episodio)
    frames_dir = ep / "frames"
    roteiro = ler_json(ep / "roteiro.json")
    cenas_3d = [c for c in roteiro["cenas"] if c.get("tipo") == "3d"]
    cen = {c["shot"]: c for c in cenas_3d}
    shots = args.shots.split(",") if args.shots else [c["shot"] for c in cenas_3d]
    for s in shots:
        if s not in cen:
            raise SystemExit(f"ERRO: shot 3d '{s}' nao existe no roteiro ({list(cen)})")

    backend = args.backend or m3d.get("backend_padrao", "gpu")
    modo = args.modo or ("frames" if args.saida_frames else m3d.get("modo_gravacao", "video"))
    usar_cdp = bool(m3d.get("captura_png_rapida", True))

    # URL do roteiro relativa a pasta motor3d (a raiz servida e o Canal2)
    rel = os.path.relpath(ep / "roteiro.json", RAIZ / "motor3d").replace("\\", "/")
    srv = servir(int(m3d.get("porta", 8765)))
    porta_srv = srv.server_address[1]
    url = (f"http://127.0.0.1:{porta_srv}{m3d.get('url_pagina', '/motor3d/index.html')}"
           f"?roteiro={urllib.parse.quote(rel, safe='/')}")
    largura, altura = int(m3d.get("largura", 1280)), int(m3d.get("altura", 720))
    fps_video = int(vcfg.get("fps", 30))
    t_inicio = time.time()
    print(f"episodio: {ep.name} | modo: {'teste' if args.teste else modo} | backend: {backend}"
          f"{'/' + str(args.angle or m3d.get('gpu_angle', 'd3d11')) if backend == 'gpu' else ''} | url: {url}", flush=True)

    resumo = {}
    webgl = "n/d"
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=m3d["chromium"], headless=True,
                                    args=args_chrome(m3d, backend, args.angle))
        ctx = browser.new_context(viewport={"width": largura, "height": altura}, device_scale_factor=1)
        page = ctx.new_page()
        page.on("console", lambda m: print("  [console]", m.type, m.text[:180]) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: print("  [pageerror]", str(e)[:300]))
        page.goto(url, wait_until="load")
        page.wait_for_function("window.__pronto === true", timeout=60000)
        webgl = page.evaluate(
            "(() => { const c=document.querySelector('canvas'); const gl=c.getContext('webgl2')||c.getContext('webgl');"
            " const e=gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'ok'; })()")
        print("pagina pronta | WebGL:", webgl, flush=True)
        if backend == "gpu" and ("SwiftShader" in webgl or "swiftshader" in webgl.lower()):
            print("AVISO: backend=gpu mas o WebGL caiu em SwiftShader; verifique drivers/flags.", flush=True)

        cdp = ctx.new_cdp_session(page) if usar_cdp else None

        def preparar(shot, i, c):
            t = i / c["fps"]
            page.evaluate("([s,t,g]) => (window.__preparaQuadroSync || window.preparaQuadro)(s,t,g)",
                          [shot, t, c["inicio_s"] + t])

        def capturar_png():
            if cdp is not None:
                r = cdp.send("Page.captureScreenshot",
                             {"format": "png", "fromSurface": True, "optimizeForSpeed": True})
                return base64.b64decode(r["data"])
            return page.screenshot(type="png")

        if args.teste:
            saida = pathlib.Path(args.saida_teste).resolve() if args.saida_teste else (frames_dir / "_teste")
            saida.mkdir(parents=True, exist_ok=True)
            amostras = [(s, t) for s, t in (m3d.get("amostras_teste") or []) if s in shots and s in cen]
            if not amostras:  # episodio sem amostras configuradas: 2 pontos por cena
                for s in shots:
                    d = float(cen[s]["duracao_s"])
                    amostras += [(s, round(min(2.0, d * 0.4), 2)), (s, round(max(0.0, d - 1.0), 2))]
            for shot, t in amostras:
                t0 = time.time()
                page.evaluate("([s,t,g]) => (window.__preparaQuadroSync || window.preparaQuadro)(s,t,g)",
                              [shot, t, cen[shot]["inicio_s"] + t])
                dest = saida / f"_teste_{shot}_{t:.1f}.png"
                dest.write_bytes(capturar_png())
                print(f"teste {shot} t={t} -> {dest} ({time.time()-t0:.2f}s)")
            browser.close()
            srv.shutdown()
            return

        if modo == "frames":
            saida_frames = pathlib.Path(args.saida_frames).resolve() if args.saida_frames else frames_dir
            saida_frames.mkdir(parents=True, exist_ok=True)
            for shot in shots:
                c = cen[shot]
                n = int(c["frames"])
                t0 = time.time()
                for i in range(n):
                    preparar(shot, i, c)
                    (saida_frames / f"3d_{shot}_{i:04d}.png").write_bytes(capturar_png())
                    if i % 30 == 0 or i == n - 1:
                        dt = time.time() - t0
                        print(f"shot {shot}: {i+1}/{n} frames ({dt:.1f}s, {(i+1)/max(dt,1e-6):.1f} fps)", flush=True)
                resumo[shot] = {"frames": n, "segundos": round(time.time() - t0, 2),
                                "inicio": c["inicio_s"], "duracao_s": c["duracao_s"], "pasta": str(saida_frames)}
        else:
            saida_videos = pathlib.Path(args.saida_video_dir).resolve() if args.saida_video_dir else (ep / "clipes_3d")
            saida_videos.mkdir(parents=True, exist_ok=True)
            vcodec = ["-c:v", vcfg.get("codec", "libx264"), "-preset", vcfg.get("preset", "medium"),
                      "-crf", str(vcfg.get("crf", 16)), "-pix_fmt", vcfg.get("pix_fmt", "yuv420p")]
            for shot in shots:
                c = cen[shot]
                n = int(c["frames"])
                fps_cena = int(c.get("fps", fps_video))
                if fps_cena != fps_video:
                    raise SystemExit(f"ERRO: cena 3d '{shot}' com fps {fps_cena} != fps final {fps_video} (ainda nao suportado)")
                dest = saida_videos / f"3d_{shot}.mp4"
                cmd = [shutil.which("ffmpeg") or "ffmpeg", "-v", "error", "-y", "-f", "image2pipe",
                       "-vcodec", "png", "-framerate", str(fps_cena),
                       "-i", "-", "-frames:v", str(n), *vcodec, "-r", str(fps_cena), "-movflags", "+faststart", str(dest)]
                errf = tempfile.TemporaryFile()
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=errf)
                t0 = time.time()
                try:
                    for i in range(n):
                        preparar(shot, i, c)
                        try:
                            proc.stdin.write(capturar_png())
                        except (BrokenPipeError, OSError):
                            break
                        if i % 30 == 0 or i == n - 1:
                            dt = time.time() - t0
                            print(f"shot {shot}: {i+1}/{n} frames ({dt:.1f}s, {(i+1)/max(dt,1e-6):.1f} fps)", flush=True)
                    try:
                        proc.stdin.close()
                    except OSError:
                        pass
                    code = proc.wait()
                finally:
                    if proc.poll() is None:
                        proc.kill()
                        proc.wait()
                    errf.seek(0)
                    err_txt = errf.read().decode("utf-8", "replace").strip()
                    errf.close()
                dt = time.time() - t0
                if code != 0 or not dest.exists() or dest.stat().st_size < 100_000:
                    if dest.exists():
                        dest.unlink()
                    raise SystemExit(f"ERRO: ffmpeg falhou na cena '{shot}' (exit={code}): {err_txt[-1200:]}")
                resumo[shot] = {"frames": n, "segundos": round(dt, 2), "fps_medio": round(n / max(dt, 1e-6), 2),
                                "inicio": c["inicio_s"], "duracao_s": c["duracao_s"], "arquivo": str(dest)}
                print(f"shot {shot}: MP4 direto -> {dest} ({resumo[shot]['fps_medio']} fps)", flush=True)
        browser.close()
    srv.shutdown()

    resumo["total_segundos"] = round(time.time() - t_inicio, 2)
    resumo["modo"] = "frames" if modo == "frames" else "video_pipe"
    resumo["backend"] = backend
    resumo["angle"] = (args.angle or m3d.get("gpu_angle", "d3d11")) if backend == "gpu" else None
    resumo["webgl"] = webgl
    resumo["captura"] = ("cdp_png_rapido" if usar_cdp else "page_screenshot") if modo != "frames" else "cdp_png_rapido"
    tmp = pathlib.Path(args.saida_tempos).resolve() if args.saida_tempos else (ep / "tempos_3d.json")
    antigo = json.loads(tmp.read_text(encoding="utf-8")) if tmp.exists() else {}
    antigo.update(resumo)
    tmp.write_text(json.dumps(antigo, indent=2) + "\n", encoding="utf-8")
    print("RENDER OK:", json.dumps(resumo, ensure_ascii=False))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
