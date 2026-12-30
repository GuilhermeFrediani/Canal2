# Benchmarks do render 3D — Passo 2 (29/12/2026)

Máquina: **AMD Radeon RX 9060 XT** (driver 32.0.32031.5009), Windows 11 (10.0.26200), Chromium 161.0.8219.4
(Playwright 1260, headless), ffmpeg 9.0.2. Episódio usado: `ep001_por_que_a_lua_nao_cai` (shots A e B, 1280×720,
30 fps, 210 quadros cada).

Arquivos desta pasta:
- `benchmark_gpu_20261229_144505.json` — saída bruta de `pipeline/benchmark_gpu.py` (45 quadros do shot A, amostra no quadro 30 = t 1,0 s).
- `amostras/bench_ep001_por_que_a_lua_nao_cai_A_*.png` — o mesmo quadro renderizado em cada backend.
- `pipe_ep001_20261229.json` — comparação ponta a ponta no modo vídeo (pipe direto para o ffmpeg) + montagem + QC.

## 1. Custo por quadro (shot A, 45 quadros)

| Backend | Renderer WebGL efetivo | Captura CDP rápida (ms/quadro) | fps | `page.screenshot()` comum (ms) | Δ vs SwiftShader (média abs /255) | Pixels > 8/255 | Pixels > 60/255 |
|---|---|---:|---:|---:|---:|---:|---:|
| SwiftShader (referência) | ANGLE (Google, Vulkan 1.3.0 SwiftShader Device (Subzero)) | 267,16 | 3,74 | 423,80 | — | — | — |
| GPU ANGLE/D3D11 (padrão) | ANGLE (AMD, AMD Radeon RX 9060 XT Direct3D11 vs_5_0 ps_5_0) | **52,03** | **19,22** | 210,78 | 3,05 | 4,54% | 98 px (0,011%) |
| GPU ANGLE/OpenGL | ANGLE (ATI Technologies Inc., AMD Radeon RX 9060 XT, OpenGL 4.5.0) | 44,02 | 22,72 | 204,23 | 3,06 | 4,55% | 141 px (0,015%) |
| GPU ANGLE/Vulkan | ANGLE (AMD, Vulkan 1.4.367, AMD proprietary driver) | 44,31 | 22,57 | 205,28 | 3,06 | 4,55% | 198 px (0,021%) |
| GPU sem flags ANGLE | ANGLE (AMD, AMD Radeon RX 9060 XT Direct3D11) | 50,46 | 19,82 | 211,72 | 3,05 | 4,54% | 98 px (0,011%) |

Leitura:
- O ganho vem de **duas mudanças somadas**: GPU real (WebGL em ~1,6 ms/quadro, medido no probe com `gl.finish()`)
  e captura PNG rápida via CDP (`Page.captureScreenshot` com `optimizeForSpeed=true`, ~51 ms, sem perda) em vez de
  `page.screenshot()` (~210 ms no GPU, ~424 ms no SwiftShader). O limite atual (~19–23 fps) é a codificação/captura do PNG.
- Fidelidade: GPU e SwiftShader não são bit a bit iguais (rasterização/arredondamento diferentes). A diferença média é
  ~3/255; a distribuição no quadro amostrado é: 308.757 px entre 1–2, 485.325 px entre 3–8, 41.301 px entre 9–25,
  406 px entre 26–60 e 98 px (>60) de 921.600 — os casos grandes ficam em bordas finas (linha da órbita, rastro,
  contornos e texto). Lado a lado, as imagens são visualmente indistinguíveis.
- `--backend gpu` com `--angle d3d11` é o padrão; `gl` e `vulkan` são alternativas (não usadas por padrão).

## 2. Ponta a ponta no modo vídeo (ep001 completo: 420 quadros, 2×210)

Cada shot é capturado em PNG na memória e enviado ao `stdin` do ffmpeg (`-f image2pipe -vcodec png`), que grava
`3d_<shot>.mp4` (libx264, preset medium, CRF 16, yuv420p, 30 fps). A montagem usa esses MP4s sem recodificar.

| Backend | Shot A | Shot B | Render 3D total | Montagem | Final | QC |
|---|---|---:|---:|---:|---|---|
| SwiftShader (`--backend swiftshader`) | 58,14 s (3,61 fps) | 56,78 s (3,70 fps) | 116,97 s | 1,26 s | 34.126.324 bytes, SHA256 `243A2E9A…783EC` — **idêntico ao `final.mp4` aprovado** | — |
| GPU D3D11 (`--backend gpu`, padrão) | 10,83 s (19,38 fps) | 10,25 s (20,50 fps) | **22,23 s** | 1,29 s | 34.045.306 bytes (34,05 MB), SHA256 `EF6BA067…38B1B` | **OK** (1280×720, 30 fps, 600 quadros, 20,000 s de vídeo / 20,033 s de contêiner, H.264 High yuv420p, AAC 44,1 kHz, −19,8 dB médio / −4,2 dB pico) |

- **Ganho do render 3D:** 116,97 s → 22,23 s = **5,26×** (SwiftShader → GPU, ambos em pipe).
  Contra o piloto (169,05 s gravando 420 PNGs em disco, 366 MB), **7,6×** — e sem nenhum PNG em disco.
- **Determinismo na GPU:** repetir o shot A na GPU produziu o mesmo MP4 byte a byte
  (`774C3A73…F7C3C`, 15.898.520 bytes) e o mesmo tempo (11,0 s, 19,1 fps). Válido para esta máquina/driver.
- **Áudio:** fluxo AAC **bit a bit idêntico** ao do `final.mp4` aprovado nos dois finais (extraído com `-c:a copy`:
  mesmos 488.123 bytes e mesmo SHA256 nos três arquivos; loudness −19,8 dB médio / −4,2 dB pico).
- **Vídeo do final GPU x aprovado:** visualmente equivalente, mas não bit a bit (esperado: rasterização GPU ≠ SwiftShader).
  O modo SwiftShader continua sendo a referência para reprodução exata do piloto.
- **Regressão do piloto:** com o `cena.js` parametrizado, o modo `frames` em SwiftShader reproduziu os 420 PNGs com
  **pixels idênticos** aos 420 de referência (0 pixels diferentes). Os arquivos PNG agora diferem em bytes porque a captura
  rápida usa outra compressão PNG (sem perda); o MP4 final, em pipe, continuou byte a byte idêntico.

## 3. Projeção para episódios longos (estimativa, não medido)

Com ~19,8 fps médios no render 3D em GPU, 1 minuto de cena 3D custa ~1.800 quadros / 19,8 ≈ **91 s de render**.
Um episódio de 8 min com 70% em 3D (336 s ≈ 10.080 quadros) ficaria em ~**8,5 min** de render 3D
(contra ~45 min em SwiftShader a 3,7 fps). O restante do tempo deve ser dominado pelos clipes H3 (~4,4 min de máquina
por clipe) e pela geração de áudio.

## 4. Como reproduzir

```powershell
cd <RAIZ_DO_PROJETO>
$wpy = 'C:\pinokio\api\wan2gp-amd\app\env\Scripts\python.exe'

# benchmark por quadro (todos os backends; salva JSON + amostras em docs/benchmarks)
& $wpy pipeline\benchmark_gpu.py --episodio ep001_por_que_a_lua_nao_cai --shot A --frames 45

# render 3D completo do ep001 em GPU -> clipes_3d/ (padrão) ou em pasta temporária
& $wpy pipeline\render_frames.py --episodio ep001_por_que_a_lua_nao_cai --modo video --backend gpu `
    --saida-video-dir "$env:TEMP\canal2_teste\clipes_3d" --saida-tempos "$env:TEMP\canal2_teste\tempos_3d.json"
py pipeline\montar_final.py --episodio ep001_por_que_a_lua_nao_cai --clipes-3d-dir "$env:TEMP\canal2_teste\clipes_3d" `
    --saida "$env:TEMP\canal2_teste\final.mp4" --saida-tempos "$env:TEMP\canal2_teste\tempos_montagem.json"
py pipeline\qc_final.py --episodio ep001_por_que_a_lua_nao_cai --arquivo "$env:TEMP\canal2_teste\final.mp4" --sem-gravar
```
