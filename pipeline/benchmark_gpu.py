# -*- coding: utf-8 -*-
"""Benchmark reproduzivel do render 3D: SwiftShader x ANGLE/D3D11 x ANGLE/OpenGL x ANGLE/Vulkan.

Uso (Python do WanGP, que tem Playwright):
    <python do WanGP> pipeline/benchmark_gpu.py --episodio ep001_por_que_a_lua_nao_cai --shot A --frames 45

Mede, para cada backend:
  - renderer WebGL efetivo (WEBGL_debug_renderer_info);
  - tempo por quadro com captura PNG rapida via CDP (Page.captureScreenshot, optimizeForSpeed=true);
  - tempo por quadro com page.screenshot() comum (amostra de 5 quadros);
  - fidelidade dos pixels contra o SwiftShader no mesmo quadro (media/max da diferenca, % de pixels > 2 e > 8).
Salva JSON em docs/benchmarks/ e as imagens da amostra em docs/benchmarks/amostras/.
"""
import argparse
import base64
import io
import json
import os
import pathlib
import platform
import sys
import time
import urllib.parse
from datetime import datetime

import numpy as np
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import RAIZ, carregar_config, ler_json, resolver_episodio
from render_frames import args_chrome, servir

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    raise SystemExit("ERRO: rode com o Python do WanGP (Playwright).")


def comparar_png(a_bytes, b_bytes):
    a = np.asarray(Image.open(io.BytesIO(a_bytes)).convert("RGB"), dtype=np.int16)
    b = np.asarray(Image.open(io.BytesIO(b_bytes)).convert("RGB"), dtype=np.int16)
    if a.shape != b.shape:
        return {"erro": f"tamanhos diferentes {a.shape} vs {b.shape}"}
    d = np.abs(a - b)
    dm = d.max(axis=2)
    total = dm.size
    return {
        "media_abs": round(float(d.mean()), 4),
        "max_diff": int(dm.max()),
        "pct_pixels_diff": round(100.0 * float((dm > 0).sum()) / total, 2),
        "pct_pixels_gt2": round(100.0 * float((dm > 2).sum()) / total, 2),
        "pct_pixels_gt8": round(100.0 * float((dm > 8).sum()) / total, 2),
    }


def executar_caso(nome, extra_args, url, largura, altura, chrom, shot, cen, frames, alvo):
    res = {"nome": nome, "args": extra_args, "ok": False}
    with sync_playwright() as p:
        t0 = time.time()
        try:
            br = p.chromium.launch(executable_path=chrom, headless=True, args=extra_args, timeout=30000)
            ctx = br.new_context(viewport={"width": largura, "height": altura}, device_scale_factor=1)
            page = ctx.new_page()
            page.goto(url, wait_until="load", timeout=60000)
            page.wait_for_function("window.__pronto === true", timeout=60000)
            res["abertura_s"] = round(time.time() - t0, 2)
            res["webgl"] = page.evaluate(
                "(() => { const c=document.querySelector('canvas'); const gl=c.getContext('webgl2')||c.getContext('webgl');"
                " const e=gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'n/d'; })()")
            res["swiftshader"] = "SwiftShader" in res["webgl"]
            cdp = ctx.new_cdp_session(page)

            def preparar(i):
                t = i / cen["fps"]
                page.evaluate("([s,t,g]) => (window.__preparaQuadroSync || window.preparaQuadro)(s,t,g)",
                              [shot, t, cen["inicio_s"] + t])

            def cap_png():
                r = cdp.send("Page.captureScreenshot", {"format": "png", "fromSurface": True, "optimizeForSpeed": True})
                return base64.b64decode(r["data"])

            page.screenshot()  # aquecimento (compila shaders, primeiro quadro)
            t1 = time.time()
            amostra = None
            for i in range(frames):
                preparar(i)
                b = cap_png()
                if i == alvo:
                    amostra = b
            dt = time.time() - t1
            res["ms_quadro_cdp_rapido"] = round(1000 * dt / frames, 2)
            res["fps_cdp_rapido"] = round(frames / dt, 2)
            res["amostra_t"] = round(alvo / cen["fps"], 3)

            # page.screenshot() comum (5 quadros) para comparar custo
            t2 = time.time()
            for i in range(5):
                preparar(i + 1)
                page.screenshot(type="png")
            res["ms_page_screenshot_comum"] = round(1000 * (time.time() - t2) / 5, 2)
            res["ok"] = True
            res["png_amostra"] = amostra
            br.close()
        except Exception as e:
            res["erro"] = str(e)[:300]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--shot", default=None, help="shot 3D (padrao: primeiro do roteiro)")
    ap.add_argument("--frames", type=int, default=45)
    ap.add_argument("--saida", default=None)
    args = ap.parse_args()

    cfg = carregar_config()
    m3d = cfg["motor3d"]
    ep = resolver_episodio(args.episodio)
    rot = ler_json(ep / "roteiro.json")
    cenas = [c for c in rot["cenas"] if c.get("tipo") == "3d"]
    shot = args.shot or cenas[0]["shot"]
    cen = next(c for c in cenas if c["shot"] == shot)
    if args.frames < 2 or args.frames > int(cen["frames"]):
        raise SystemExit(f"ERRO: --frames deve ficar entre 2 e {cen['frames']}")
    alvo = min(30, args.frames - 1)
    largura, altura = int(m3d["largura"]), int(m3d["altura"])
    rel = os.path.relpath(ep / "roteiro.json", RAIZ / "motor3d").replace("\\", "/")
    srv = servir(int(m3d.get("porta", 8765)))
    porta = srv.server_address[1]
    url = f"http://127.0.0.1:{porta}{m3d.get('url_pagina', '/motor3d/index.html')}?roteiro={urllib.parse.quote(rel, safe='/')}"
    chrom = m3d["chromium"]

    base = [x for x in m3d.get("args_base", [])]
    gpu_padrao = base + ["--ignore-gpu-blocklist", "--enable-gpu", "--enable-webgl"]
    casos = [
        ("swiftshader", args_chrome(m3d, "swiftshader")),
        ("gpu_d3d11", args_chrome(m3d, "gpu", "d3d11")),
        ("gpu_gl", args_chrome(m3d, "gpu", "gl")),
        ("gpu_vulkan", args_chrome(m3d, "gpu", "vulkan")),
        ("gpu_padrao", gpu_padrao),
    ]
    resultados, ref = [], None
    for nome, extra in casos:
        r = executar_caso(nome, extra, url, largura, altura, chrom, shot, cen, args.frames, alvo)
        png = r.pop("png_amostra", None)
        if r.get("ok") and png is not None:
            if nome == "swiftshader":
                ref = png
            elif ref is not None:
                r["fidelidade_vs_swiftshader"] = comparar_png(png, ref)
        r["amostra_png"] = nome
        resultados.append(r)
        print(json.dumps({k: v for k, v in r.items() if k not in ("args",)}, ensure_ascii=False), flush=True)
        if png is not None:
            pasta = RAIZ / "docs" / "benchmarks" / "amostras"
            pasta.mkdir(parents=True, exist_ok=True)
            (pasta / f"bench_{ep.name}_{shot}_{nome}.png").write_bytes(png)
    srv.shutdown()

    agora = datetime.now()
    saida = (pathlib.Path(args.saida).resolve() if args.saida
             else RAIZ / "docs" / "benchmarks" / f"benchmark_gpu_{agora.strftime('%Y%m%d_%H%M%S')}.json")
    dados = {
        "data": agora.strftime("%Y-%m-%d %H:%M:%S"),
        "maquina": {"sistema": platform.platform(), "processador": platform.processor() or "n/d"},
        "episodio": ep.name, "shot": shot, "frames_medidos": args.frames, "quadro_amostra": alvo,
        "chromium": chrom, "resultados": resultados,
    }
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BENCHMARK:", saida)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
