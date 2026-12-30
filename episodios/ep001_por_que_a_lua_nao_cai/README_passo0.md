# teste-canal2 — piloto de vídeo curto (20 s) com cena 3D cartoon + 1 clipe H3 + narração + música

> **Nota (passo 1, 29/12/2026):** documento histórico do passo 0. A pasta `teste-canal2/` foi isolada em
> `<RAIZ_DO_PROJETO>\` e reorganizada; os caminhos e comandos abaixo foram substituídos
> pelos do `README.md` e do `REGISTRO_DO_PROJETO.md` na raiz do Canal2. O `final.mp4` e os arquivos de
> mídia continuam os mesmos (SHA256 conferidos).

**Tema:** "Por que a Lua não cai?" (curiosidade de astronomia com números reais).
**Resultado:** [`final.mp4`](final.mp4) — 1280×720, 30 fps, 20,03 s, H.264 + AAC, 34,1 MB.

## Estrutura

```
teste-canal2/
├── dados/
│   ├── roteiro.json            # fonte da verdade: cenas, textos, números, tempos, narração
│   ├── tempos.json             # tempos medidos de todas as etapas
│   ├── gerar_roteiro.py        # escreve o roteiro.json
│   ├── gerar_audio.py          # narração (edge-tts) + música (numpy)
│   ├── montar_final.py         # ffmpeg: 3 segmentos + narração + música -> final.mp4
│   ├── consolidar_tempos.py    # consolida tempos.json
│   └── audio/                  # narracao_n1..n3.mp3 + musica.wav
├── cenas3d/
│   ├── index.html, cena.js     # Three.js: MeshToonMaterial (4 faixas) + contorno inverted hull +
│   │                           #   bloom HDR (UnrealBloomPass) + vinheta/granulado + câmera em dolly
│   ├── render_frames.py        # Playwright + Chromium headless: quadro a quadro, tempo fixo 30 fps
│   └── package.json / node_modules (three@0.170.0)
├── clipes_h3/
│   ├── h3_settings.json        # overlay MiniMax H3 (864×480, 4 steps, seed 8001, 6 s)
│   ├── h3_lua_orbita.mp4       # clipe gerado (158 frames, 6,683 s @24 fps, com áudio nativo)
│   ├── rodar_h3.ps1            # executa gen_test.py e copia o MP4
│   └── CANAL2_H3_*             # logs, memória, watchdog e summary do H3
├── frames/
│   ├── 3d_A_0000..0209.png     # 210 quadros da cena 3D A (0–7 s)
│   ├── 3d_B_0000..0209.png     # 210 quadros da cena 3D B (13–20 s)
│   ├── h3_amostras/            # quadros de conferência do clipe H3
│   └── amostras_final/         # quadros extraídos do final.mp4
└── final.mp4
```

## Roteiro (20,03 s)

| Tempo | Cena | Conteúdo | Números |
|---|---|---|---|
| 0,00–7,00 s | **3D cartoon A** (210 frames) | Lua orbitando a Terra; seta de gravidade; título "Por que a Lua não cai?"; legenda "A Lua cai sem parar..." | 384.400 km · 27,3 dias |
| 7,00–13,03 s | **H3** (6,03 s usados) | Lua gigante em primeiro plano orbitando a Terra, luz solar rasante, poeira estelar | — |
| 13,03–20,03 s | **3D cartoon B** (210 frames) | Lua deixa o rastro da órbita; setas de velocidade (ciano) e gravidade (laranja); banner "Ela cai... e erra o alvo. Sempre." | 3.680 km/h · 1,5 mm/s |

**Narração (pt-BR, FranciscaNeural, +12% a +22%):**
1. `0,25–6,99 s`: "Por que a Lua não cai? A Lua cai, sim! A cada segundo, ela cai quase um milímetro e meio em direção à Terra."
2. `7,15–13,03 s`: "Mas ela anda a três mil seiscentos e oitenta quilômetros por hora para o lado. Resultado: erra o alvo."
3. `13,29–19,10 s`: "É uma queda que nunca chega ao chão. Uma volta completa leva vinte e sete vírgula três dias."

Os números animados dos cards (contagem crescente) e a legenda vêm do `roteiro.json`; a página Three.js faz `fetch('../dados/roteiro.json')`.

## Tempos medidos (ver `dados/tempos.json`)

| Etapa | Tempo | Observação |
|---|---|---|
| Roteiro + áudio (3 narrações + música) | **19,1 s** | TTS via internet: 19,05 s; música numpy: 0,09 s |
| Cena 3D (420 quadros, 1280×720) | **169,1 s** | A: 87,7 s (210 fr, 2,4 fps); B: 77,6 s (210 fr, 2,7 fps); Chromium headless em SwiftShader (software) |
| Clipe H3 (1 clipe, 6 s pedidos) | **265,1 s de parede** | efetivo submit→MP4: 221,3 s; VRAM reservada máx.: 3.374 MB; 13:23:21→13:27:46 |
| Montagem ffmpeg (final) | **4,5 s** | seg A 1,69 s + seg H3 0,92 s + seg B 1,55 s + concat/áudio/mux 0,35 s |
| **Soma das etapas (em série)** | **457,8 s ≈ 7,6 min** | |
| **Parede real (início do áudio → final.mp4)** | **534,4 s ≈ 8,9 min** | 13:22:32 → 13:31:26; H3 rodou em paralelo ao render 3D |
| Parede (início do H3 → final.mp4) | 490,9 s ≈ 8,2 min | 13:23:21 → 13:31:26 |

**Ganho vs. H3 puro:** o episódio de 60 s só com H3 (6 clipes de 10 s) levava ~66–69 min. Aqui o H3 foi usado em **um** clipe de 6 s (4,4 min de parede), e as duas cenas didáticas saíram do Three.js em 2,8 min — as 3D rodaram em paralelo com o H3.

## Como reproduzir

```powershell
cd teste-canal2
py dados\gerar_roteiro.py        # escreve dados/roteiro.json
py dados\gerar_audio.py          # requer edge-tts instalado; gera narração e música
& 'C:\pinokio\api\wan2gp-amd\app\env\Scripts\python.exe' cenas3d\render_frames.py   # 420 PNGs em frames/
powershell -File clipes_h3\rodar_h3.ps1                                               # 1 clipe H3 (~4,4 min)
py dados\montar_final.py         # ffmpeg -> final.mp4
py dados\consolidar_tempos.py    # dados/tempos.json
```

## Conferência técnica do final.mp4
- Vídeo: H.264 High, 1280×720, 30 fps, 600 frames, 20,033 s.
- Áudio: AAC 44,1 kHz estéreo; volume médio −19,8 dB, pico −4,2 dB (medido por `volumedetect`; **não ouvido por audição**).
- H3 nativo: 864×480, 24 fps, 158 frames (6,683 s), H.264 + AAC; usado com `fps=30,scale=1280:720` e corte em 181 frames (6,033 s). O áudio nativo do H3 foi descartado no final (trilha + narração próprias).
- Quadros de amostra do resultado em `frames/amostras_final/` (t = 0,8 s … 19,3 s).

## Observações e limitações
- **Estilo:** o corte do cartoon (Three.js) para o H3 fotorrealista-cinematográfico é proposital como "cena uau", mas a diferença de estilo é grande; se incomodar, o próximo teste pode pedir ao H3 um visual cartoon/Pixar ou usar um clipe mais curto (4 s).
- **H3:** pedido de "6s" entregou 158 frames (6,683 s). Duração real do clipe H3 e do corte usado estão registradas no `roteiro.json`.
- **3D:** os continentes da Terra são blobs estilizados (não mapa real); render em software (SwiftShader) — numa GPU dedicada ou removendo um efeito pesado (bloom/4×MSAA) ficaria bem mais rápido.
- **Narração/música:** geradas por máquina; não foram ouvidas nesta sessão (só medidas). A música é um leito sintetizado simples (Lá menor, 100 bpm, pad + arpejo + baixo), volume 0,16 no mix.
- **Limpeza (pedido anterior):** geração do Wan interrompida; modelos e vídeos de teste removidos — ver `../LIMPEZA_TESTES_20261229.txt` (21,22 GB liberados; MiniMax H3 preservado).
