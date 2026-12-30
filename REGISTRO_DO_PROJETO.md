# Registro do Projeto — Canal 2

> **Como usar este arquivo:** ele é o registro cumulativo do projeto. Ao final de **cada passo**,
> acrescentar uma nova seção (data, objetivo, o que foi feito, como foi feito, resultados, pendências)
> e atualizar o "Histórico rápido" abaixo. Os passos ficam em ordem cronológica; o mais recente fica no fim.
> Última atualização: **2026-12-30 13:33** (Passo 7 concluído: teste de tema novo `ep003` — biologia microscópica com preset microscopio/materiais orgânico+PBR/DOF no Loop de 4 Passos, QC OK).

## Histórico rápido

| Passo | Data | Resumo | Resultado |
|---|---|---|---|
| 0 | 29/12/2026 | Piloto `teste-canal2/` (20 s, "Por que a Lua não cai?"): 3D cartoon + 1 clipe H3 + narração + música | `final.mp4` 20,03 s aprovado pelo usuário; 8,9 min de parede |
| 1 | 29/12/2026 | Isolamento em `<RAIZ_DO_PROJETO>\`, pipeline parametrizado por episódio, harness do H3 copiado, registro e validação | Re-render 3D 420/420 quadros e montagem reproduzem o `final.mp4` **bit a bit** (SHA256 `243A2E9A…783EC`) |
| 2 | 29/12/2026 | GPU real (ANGLE/D3D11) + pipe direto PNG→ffmpeg, motor 3D parametrizável, timeline pela narração, fontes confiáveis (`fontes.py`/`fontes.json`), guia editorial e benchmarks | Ep001 em GPU+pipe: **22,23 s** (5,3× vs SwiftShader em pipe; 7,6× vs piloto), QC OK e shot determinístico; SwiftShader em pipe continua **bit a bit** igual ao aprovado (`243A2E9A…783EC`); 2 episódios sintéticos validados e removidos; piloto intocado |
| 3 | 30/12/2026 | Primeiro episódio longo `ep002` ("E se a água dos seus oceanos não veio daqui?"): 3 clipes H3 novos (`gerar_h3.py` validado de ponta a ponta), montagem e QC | `final.mp4` **342,933 s** (5:43), 1280×720/30 fps, 10.288 quadros, 183,0 MB, **QC OK**; H3 total 610,8 s de processo (3 clipes); 3D 374,55 s; soma em série 994,4 s (~16,6 min); piloto intocado |
| 4 | 30/12/2026 | Correção anti-loop de todo o pipeline (pedido do usuário após o ep002): motor com tipos `superficie`/`descida`, validador `revisar_roteiro.py`, regras no guia/modelo/README | Cenas novas validadas por inspeção (`--teste` GPU, amostras em `docs/exemplos/amostras_tipos/`); regressão do ep001 **420/420 quadros pixel-idênticos**; validador reprova os problemas do ep002 (loop contexto→mecanismo, cena de 116 s com 2 eventos, 3 cards, H3 5%) — ep002 **não** regravado neste passo |
| 5 | 30/12/2026 | Padrão permanente de cortes rápidos/ângulos/interface limpa/gráfico (Fresnel, atmosfera, sombras, câmera orgânica, relevo, partículas) no motor, guia e validador; piloto da Lua refeito como `ep001_v2` | `ep001_v2/final.mp4` **32,2 s**, 966 quadros, **QC OK**, validador OK (H3 12,4%); regressão do ep001 outra vez **420/420 pixel-idênticos** (padrão novo desligado só no legado A/B); ep001 aprovado e ep002 intocados |
| 6 | 30/12/2026 | Arquitetura modular do motor (`motor3d/cenas3d/`: materiais PBR/Fresnel/SSS/deslocamento, luzes por tema, câmera diretora, partículas paramétricas, DOF/motion-blur opcionais, instâncias) + Loop de 4 Passos no schema/validador/guia; piloto v2 reestruturado com H3 novo no drible | Módulos validados em episódio sintético (microscópio/orgânico e estúdio/instâncias); `ep001_v2/final.mp4` **40,333 s**, 1.210 quadros, **QC OK**, validador limpo (H3 22,3%); regressão do ep001 **420/420 pixel-idênticos** |
| 7 | 30/12/2026 | Teste de tema novo `ep003` (biologia microscópica: glóbulo branco caçando bactéria) exercitando preset `microscopio`, `organico_fresnel`+deslocamento, PBR, fluxo `dados`, DOF e `orbital_focus`/`cut_zoom` no Loop de 4 Passos, com 2 H3 novos | `ep003/final.mp4` **41,9 s**, 1.257 quadros, **QC OK**, validador limpo (H3 22,7%), fontes OK sem avisos; H3 222,2 s + 224,0 s; render 3D 49,7 s |

---

## O que é o projeto

**Canal 2** é um projeto de canal de vídeos didáticos em português, com meta de **7 a 10 minutos por episódio**,
conteúdo educacional verificado (sem achismos; cada número/afirmação com fonte) e produção barata. O formato
nasceu do piloto de 20 s "Por que a Lua não cai?" e combina:

- **Cenas 3D cartoon determinísticas** — Three.js (toon shading em 4 faixas, contorno inverted-hull, bloom HDR,
  vinheta + grão, câmera em dolly), renderizadas quadro a quadro com Playwright/Chromium headless em tempo fixo
  (o resultado não depende da velocidade do PC). Servem para explicar com diagramas, números animados e analogias.
- **Clipes "uau" do MiniMax H3** — usados com parcimônia (1 a cada 2–3 min, ~5–7 s cada) nos ganchos e viradas,
  porque cada clipe custa ~4,4 min de máquina. O áudio nativo do H3 é descartado.
- **Narração pt-BR** — TTS `edge-tts` (voz `pt-BR-FranciscaNeural`, taxa por parágrafo) e **trilha própria**
  sintetizada em numpy (sem royalties).
- **Montagem ffmpeg** — segmentos de vídeo + narração posicionada + música mixados numa única chamada; tempos
  medidos em `tempos.json`; QC técnico em `qc_final.py`.

**Princípios:** conteúdo verídico e checável; custo controlado; render reproduzível (hashes e tempos registrados);
não alterar o `wgp_config.json` de produção nem o harness original `gen_test.py` (que é copiado bit a bit).

**Relação com o projeto antigo:** o Canal 2 foi separado de `PROJETO_MINIMAX_H3_RECUPERADO` em 29/12/2026.
O Pinokio/WanGP, os modelos (MiniMax H3 etc.) e o harness continuam no local original e são apenas usados por
referência (caminhos em `config/canal.json`). A pasta `teste-canal2/` foi removida do projeto antigo.

### Estrutura atual (Passo 1)

```
Canal2/
├── README.md                       # visão geral, estrutura e comandos
├── REGISTRO_DO_PROJETO.md          # este arquivo
├── MANIFEST_SHA256_passo1.txt      # hashes dos arquivos do projeto e do ambiente
├── config/canal.json               # parâmetros: vídeo, áudio, motor 3D, H3, episódio padrão
├── pipeline/
│   ├── canal_comum.py              # helpers (config, episódio, JSON)
│   ├── gerar_audio.py              # narração edge-tts + música numpy
│   ├── render_frames.py            # Playwright + Chromium: PNGs 3D + tempos_3d.json
│   ├── montar_final.py             # ffmpeg: cenas (3D/H3) + narração + música -> final.mp4
│   ├── consolidar_tempos.py        # tempos.json (etapas + parede)
│   ├── gerar_h3.py                 # wrapper H3: chama gen_test.py e arquiva no episódio
│   ├── qc_final.py                 # QC técnico do final.mp4 (ffprobe, volumedetect, SHA256)
│   └── gen_test.py                 # cópia fiel do harness original (NÃO editar)
├── motor3d/                        # index.html, cena.js, three@0.170.0 (node_modules)
├── assets/                         # ativos compartilhados (por enquanto só README)
├── docs/                           # guias futuros (por enquanto só README)
└── episodios/ep001_por_que_a_lua_nao_cai/
    ├── roteiro.json, gerar_roteiro.py, README_passo0.md, MANIFEST_SHA256_passo0.txt
    ├── audio/ (3 MP3 + musica.wav), frames/ (420 PNGs 3D + 16 amostras)
    ├── clipes_h3/ (h3_settings.json, h3_lua_orbita.mp4, logs/telemetria, rodar_h3.ps1)
    ├── tempos.json, tempos_3d.json, tempos_audio.json, tempos_montagem.json
    └── final.mp4, qc_final.json
```

---

## Passo 0 — Piloto `teste-canal2/` (29/12/2026, antes do isolamento)

**O que foi feito:** vídeo curto de 20 s respondendo "Por que a Lua não cai?" com números reais
(distância Terra–Lua 384.400 km; período orbital 27,3 dias; velocidade orbital 3.680 km/h; queda ≈ 1,5 mm/s):
cena 3D cartoon A (0–7 s, Lua orbitando, cards 384.400 km e 27,3 dias) → clipe H3 (7–13,03 s, Lua gigante
sobre a Terra, cinematográfico) → cena 3D cartoon B (13,03–20 s, setas de velocidade e gravidade, banner
"Ela cai... e erra o alvo. Sempre."). Narração em 3 trechos (voz Francisca, +18%/+22%/+12%) e música sintetizada
(volume 0,16 no mix).

**Tempos medidos (arquivo do episódio: `tempos.json`):**

| Etapa | Tempo | Observação |
|---|---|---|
| Roteiro + áudio (TTS + música) | 19,14 s | TTS 19,05 s + música 0,09 s |
| Cenas 3D (420 quadros, 1280×720) | 169,05 s | A 87,73 s + B 77,63 s; SwiftShader ~2,4–2,7 fps |
| 1 clipe H3 (6 s pedidos) | 265,1 s de parede | efetivo submit→MP4 221,3 s; VRAM reservada máx. 3.374 MB; 13:23:21→13:27:46 |
| Montagem ffmpeg | 4,51 s | seg_A 1,69 + seg_h3 0,92 + seg_B 1,55 + concat/áudio/mux 0,35 |
| **Soma em série** | **457,8 s ≈ 7,6 min** | |
| **Parede real (áudio → final)** | **534,4 s ≈ 8,9 min** | 13:22:32 → 13:31:26; H3 em paralelo ao render 3D |

**Resultado:** `final.mp4` 1280×720, 30 fps, H.264 + AAC, 34,13 MB, SHA256
`243A2E9A95334E4750CACE5744CD2035E3AD3DBE2452FFC2942F89F8D80783EC`; áudio médio −19,8 dB / pico −4,2 dB
(não ouvido por audição). H3 real: 864×480, 24 fps, 158 quadros, 6,683 s; usados 181 quadros convertidos a 30 fps
(6,042 s). Pasta original: 436,3 MB (366,3 MB de PNGs). O usuário aprovou o resultado ("ficou muito bom") e pediu
a separação do projeto e evolução para vídeos de 7–10 min com fontes verídicas.

---

## Passo 1 — Isolamento e reorganização em `Canal2/` (29/12/2026)

### Objetivo
Separar o piloto do projeto `PROJETO_MINIMAX_H3_RECUPERADO`, criar o projeto isolado `Canal2/` com estrutura
reutilizável, copiar o harness do H3 sem alterá-lo, ajustar caminhos, validar que o piloto continua reproduzindo
e registrar tudo neste arquivo.

### O que foi feito (e como)

1. **Criação do projeto isolado** em `<RAIZ_DO_PROJETO>\` com `config/`, `pipeline/`, `motor3d/`,
   `assets/`, `docs/` e `episodios/ep001_por_que_a_lua_nao_cai/`.
   - `motor3d/` recebeu `cena.js`, `index.html`, `package.json`, `package-lock.json`, `node_modules/` (three@0.170.0).
   - `ep001/` recebeu `frames/`, `clipes_h3/`, `final.mp4`, `audio/` (movidos de `dados/audio`), `roteiro.json`,
     `gerar_roteiro.py`, `tempos*.json`, `MANIFEST_SHA256_passo0.txt` (renomeado de `MANIFEST_SHA256.txt`) e
     `README_passo0.md` (renomeado de `README.md`).
   - A pasta antiga `teste-canal2/` foi removida do projeto original depois de conferido que só restavam scripts
     já migrados/reescritos e uma pasta de áudio vazia.
2. **Harness do H3 copiado sem alteração:** `fazedor de histórias/pipeline/gen_test.py` →
   `Canal2/pipeline/gen_test.py`. SHA256 do original e da cópia: `3FEA3EA8B803C61ABB0FC8D189595A32E0CC3A962A87D73C011E4DFF99BCD08D`
   (idênticos). O original não foi tocado.
3. **Configuração central** `config/canal.json`: canal, episódio padrão, vídeo (1280×720, 30 fps, x264 CRF 16),
   áudio (voz/rate, volumes 1,18 e 0,16, AAC 192 kbps), motor 3D (Chromium, porta, SwiftShader, amostras de teste)
   e H3 (Python do WanGP, app root, parâmetros de referência, URL do LoRA pi_4step).
4. **Pipeline reescrito/adaptado** (todos aceitam `--episodio`; caminhos relativos à pasta do episódio):
   - `canal_comum.py` (novo): carrega config, resolve episódio (nome, relativo ou absoluto), lê/grava JSON.
   - `gerar_audio.py` (migrado de `dados/gerar_audio.py`): grava nos caminhos do roteiro (`audio/...`), usa voz/rate
     de `config/canal.json` (o roteiro pode sobrescrever), atualiza `duracao_s` e `tempos_audio.json`. Síntese da
     música mantida idêntica à do piloto.
   - `render_frames.py` (migrado de `cenas3d/render_frames.py`): passa a servir a raiz do `Canal2/` e abre
     `/motor3d/index.html?roteiro=../episodios/<ep>/roteiro.json`; Chromium/porta/resolução vêm da config; novas
     opções `--saida-teste`, `--saida-frames`, `--saida-tempos` (para validar sem sobrescrever o piloto); grava
     `tempos_3d.json` no episódio; erro amigável se o Playwright não existir no Python usado.
   - `montar_final.py` (migrado de `dados/montar_final.py`): gera um segmento por cena na ordem de `roteiro.cenas`
     (suporta qualquer número de cenas 3D e de clipes H3), usa pasta temporária fora do episódio (removida ao
     final), aceita `--saida`, `--saida-tempos`, `--frames-dir`; mantém a montagem numa única chamada ffmpeg
     (concat demuxer + narração + música + AAC `+faststart`).
   - `consolidar_tempos.py` (migrado): aceita qualquer conjunto de shots 3D, procura automaticamente
     `*wallclock*.txt`, `*summary.json` e o primeiro MP4 em `clipes_h3/`; opção `--saida`.
   - `gerar_h3.py` (novo): wrapper do MiniMax H3. Chama `pipeline/gen_test.py` com o Python do WanGP, arquiva a
     telemetria (`<tag>_*`) em `clipes_h3/`, copia o MP4 gerado para o nome pedido, grava `h3_wallclock.txt` e
     `h3_ambiente.txt` (SHA256 de `wgp_config.json` antes/depois, sem alterá-lo). Sem retry automático.
   - `qc_final.py` (novo): confere resolução, fps, codecs, pix_fmt, quadros, duração (vídeo e contêiner), presença de
     áudio, loudness (média entre −30 e −12 dB, pico ≤ −0,5 dB), SHA256; grava `qc_final.json`; sai com código 1 se
     algum check falhar. Tolerância de 1 quadro porque o `-shortest` do mux pode remover o último quadro no limite
     (no ep001: 601 quadros planejados → 600 no arquivo; vídeo 20,000 s; contêiner 20,033 s).
5. **Motor 3D ajustado para o projeto isolado** (`motor3d/cena.js`, `motor3d/index.html`):
   - o roteiro é carregado de `?roteiro=<caminho relativo a motor3d/>` (padrão: `../episodios/ep001_por_que_a_lua_nao_cai/roteiro.json`);
   - título, banner final, momento do banner (`textos.banner_t_inicio`) e tarja vêm do `roteiro.json`
     (`titulo_html`, `textos.final_html`, `textos.tarja`), removendo os textos fixos de título/banner do código;
   - `<title>` da página atualizado e favicon `data:,` para eliminar o 404 de `/favicon.ico`.
   - As regras visuais específicas do ep001 (órbitas, setas, cards, anotações) continuam no `cena.js` — a
     generalização do motor é o Passo 2.
6. **Episódio ep001 atualizado:**
   - `gerar_roteiro.py` agora grava caminhos `audio/narracao_n*.mp3` e `audio/musica.wav`, inclui os campos de HTML
     (`titulo_html`, `textos.final_html`, `textos.banner_t_inicio`), registra os dados reais do H3 (158 quadros /
     6,683 s; 181 usados no corte) e **preserva durações já medidas** ao ser reexecutado.
   - `roteiro.json` regenerado por esse script: hash antigo `A7ACD55E…` → novo
     `7B0E3F0B5ADDE0508E746121638192DA6EC84F7E3ADE247DFBCCACBB4FC1CCED`. Mudaram apenas os caminhos de áudio
     e os novos campos de texto/HTML; números, tempos e textos são os mesmos.
   - `clipes_h3/rodar_h3.ps1` reescrito para chamar `pipeline/gerar_h3.py` (mesmo uso: `powershell -File ...\rodar_h3.ps1`).
   - `README_passo0.md` recebeu nota no topo indicando que é documento histórico do passo 0.
7. **Documentação:** `README.md` na raiz (estrutura, comandos, ambiente, pendências), `assets/README.md`,
   `docs/README.md`, este registro e `MANIFEST_SHA256_passo1.txt` (hashes dos arquivos e do ambiente).

### Como foi validado (resultados medidos)

| Verificação | Como | Resultado |
|---|---|---|
| Integridade da mídia após a movimentação | SHA256 dos arquivos contra `MANIFEST_SHA256_passo0.txt` | **OK** — `final.mp4` `243A…83EC`, H3 `D183…3BDF`, músicas e 3 narrações, `h3_settings.json`, `tempos.json` iguais aos do passo 0 |
| Re-render 3D completo pelo pipeline novo | `render_frames.py` para pasta temporária (`--saida-frames/--saida-tempos`) | **420/420 PNGs com SHA256 idêntico** aos do piloto; 387.072.000 pixels comparados, 0 diferentes; **165,68 s** (A 86,18 s, B 77,80 s; 2,4/2,7 fps) |
| Montagem com os frames do piloto | `montar_final.py --saida/--saida-tempos` temporários | **SHA256 idêntico** ao `final.mp4` original (`243A…83EC`); 4,47 s; 34,13 MB; 20,033 s |
| Montagem com os 420 frames re-renderizados | `montar_final.py --frames-dir <temp>` | **SHA256 idêntico** ao original (`243A…83EC`); 4,52 s; 34,13 MB |
| Amostras `--teste` (5 quadros, 6,8 s) | duas execuções + comparação por pixel com os quadros sequenciais do piloto | duas execuções **bit-idênticas entre si**; contra o piloto, diferenças só de antialiasing (A: no máx. 407 px de 921.600, maxdiff 1/255; B: no máx. 2.177 px, sendo 3 px na borda arredondada da tarja com maxdiff 29/255 e o restante ≤ 2/255) — atribuídas ao estado de composição do Chromium ao pular quadros; **não ocorrem no render sequencial** (420/420 idênticos). Usar `--teste` só para inspeção visual |
| `consolidar_tempos.py` | `--saida` temporário + comparação JSON | **JSON equivalente** ao `tempos.json` do piloto (parede 534,4 s; H3→final 490,9 s; soma em série 457,8 s) |
| `gerar_audio.py` em episódio temporário `_smoke_audio` (removido) | execução completa com `py` do sistema | **OK** em 7,64 s (TTS 7,51 s + música 0,13 s); música **bit-idêntica** (`A093…3A74`); durações 6,744 / 5,88 / 5,808 s iguais; os MP3 do edge-tts **não são bit-determinísticos** entre chamadas (bytes diferentes, mesma duração) |
| `qc_final.py` no `final.mp4` | execução real → `qc_final.json` | **QC OK** — 1280×720, 30 fps, 600 quadros (vídeo 20,000 s; contêiner 20,033 s), H.264 High yuv420p, AAC 44,1 kHz estéreo, médio −19,8 dB, pico −4,2 dB, 13.628 kbps, 34,13 MB |
| Compilação e `--help` dos scripts | `py -m py_compile` em todos + `--help` dos utilitários principais | **OK** (sem erros de sintaxe/importação) |
| `pipeline/gerar_h3.py` de ponta a ponta | não executado | implementado, compilado e com `--help` OK; **não rodado** para não sobrescrever o clipe/logs aprovados do ep001 nem gastar ~4,4 min de GPU. Validar no primeiro clipe novo |
| Ambiente preservado | SHA256 e mtime | `wgp_config.json` do Pinokio **não alterado**: SHA256 `0919CF4875E04360AC129B00E232EB16B0C9D07F151F425541FF93975522E806`, mtime **25/12/2026 19:23:10** (anterior a este projeto). A cópia recuperada de referência em `RECUPERACAO\config\wgp_config.json` tem SHA256 `E87A27DEA2BD15DA387C705EAC1B3471B739795C325820626355B2045D0959B1` (intacta). `gen_test.py` original e cópia: `3FEA3E…CD08D` |

**Tamanho do projeto após o Passo 1:** 436,3 MB (366,3 MB são os 420 PNGs de `frames/`; 26,2 MB de `node_modules/`).
**Amostras:** 11 quadros em `frames/amostras_final/` e 5 em `frames/h3_amostras/`.

### Hashes principais (lista completa em `MANIFEST_SHA256_passo1.txt`)

| Arquivo | SHA256 |
|---|---|
| `episodios/ep001_por_que_a_lua_nao_cai/final.mp4` | `243A2E9A95334E4750CACE5744CD2035E3AD3DBE2452FFC2942F89F8D80783EC` |
| `episodios/ep001_por_que_a_lua_nao_cai/roteiro.json` | `7B0E3F0B5ADDE0508E746121638192DA6EC84F7E3ADE247DFBCCACBB4FC1CCED` |
| `episodios/ep001_por_que_a_lua_nao_cai/clipes_h3/h3_lua_orbita.mp4` | `D1831E0A3332D11D03FD01006416C9043E0A9FC1953FBFFD78043F9506133BDF` |
| `pipeline/gen_test.py` (= original) | `3FEA3EA8B803C61ABB0FC8D189595A32E0CC3A962A87D73C011E4DFF99BCD08D` |
| `motor3d/cena.js` | `ABF0EE683464A994F4517605DF6BFAE1BD2BE651F8644C9B7CFCAC7AACC2DB13` |
| `motor3d/index.html` | `479597C8C5EDF3FF17CDB0B7D4915D7BC07BDA3D5411AE980A8801FFDF62B2D5` |

### Decisões e observações do Passo 1

- **Isolamento sem duplicar o pesado:** modelos e WanGP continuam no Pinokio; o `Canal2/` guarda só scripts,
  cenas, dados e saídas. Episódios devem ficar em `Canal2/episodios/<nome>/` porque o servidor HTTP do
  `render_frames.py` serve a raiz do `Canal2/` e o roteiro é buscado por caminho relativo a `motor3d/`.
- **`roteiro.json` é a fonte da verdade:** caminhos de áudio/clipes são relativos à pasta do episódio; textos de
  título/banner podem ter HTML (`titulo_html`, `textos.final_html`) para o overlay.
- **`--teste` não é prova de determinismo:** os 5 quadros de amostra (pulando tempos) diferem do render sequencial
  em pixels de antialiasing; a prova de reprodução é o render sequencial completo (420/420 idênticos).
- **Áudio:** a música é determinística (bit-idêntica); o TTS do edge-tts não é bit-determinístico (mesma duração,
  bytes diferentes). O `edge-tts` é um serviço não oficial da Microsoft — para canal monetizado, avaliar voz própria
  ou TTS com licença comercial (decisão ainda pendente, sem impacto técnico agora).
- **Limitações que continuam:** `motor3d/cena.js` ainda tem lógica específica do ep001; a timeline do roteiro é fixa
  (não é calculada pela duração da narração); render 3D em SwiftShader (~2,5 fps) — 8 min majoritariamente 3D
  levariam ~1 h; `frames/` com PNGs (366 MB); narração/música do piloto foram medidas, mas não ouvidas por audição;
  o `final.mp4` original **não foi reescrito** em nenhum teste (todos os testes geraram arquivos temporários e
  gravaram tempos em caminhos temporários).

### Pendências / próximos passos (proposto para o Passo 2)

1. **Benchmark de GPU** no Chromium headless (ANGLE/D3D11 ou Vulkan na RX 9060 XT) para o render 3D; comparar
   fidelidade de pixels com o SwiftShader e definir 720p/30 vs. 1080p/30 e/ou 24 fps.
2. **Motor 3D parametrizável:** mover para dados/config as órbitas, câmeras, setas, anotações e tempos de overlay
   hoje fixos no `cena.js`; criar componentes reutilizáveis (órbita, diagrama com setas, contador, comparação de
   escala, linha do tempo, quiz) e uma cartela de fontes.
3. **Timeline guiada pela narração:** gerar áudio por parágrafo, medir durações e calcular automaticamente
   `inicio_s`/`fim_s` das cenas/cards (hoje os tempos são fixos no roteiro).
4. **Ep001 completo (7–10 min):** pesquisa com `fontes.json` (afirmação → número → fonte primária/URL → data),
   roteiro de ~1.100–1.300 palavras, 4–6 capítulos, 4–6 clipes H3, narração, legendas `.srt`, thumbnail e ficha
   técnica; rodar e cronometrar para calibrar o custo real de um episódio longo.
5. **Guia editorial e checklist de checagem** (duas leituras, revisão de unidades/arredondamentos, conferência
   card × narração × legenda, aviso de valores aproximados) em `docs/`.
6. **Validar `gerar_h3.py` de ponta a ponta** no primeiro clipe novo e registrar tempos/VRAM.

### Modelo para os próximos registros

```
## Passo N — <título> (<data>)
### Objetivo
### O que foi feito (e como)
### Como foi validado (resultados medidos)
### Arquivos e hashes relevantes
### Decisões, problemas e pendências
```

---

## Passo 2 — GPU real, pipe direto, motor parametrizável, timeline pela narração e fontes confiáveis (29/12/2026)

### Objetivo
Sair do render por software (SwiftShader, ~2,5–3,7 fps) para a GPU real da máquina (AMD RX 9060 XT via
ANGLE), eliminar a escrita de centenas de PNGs no disco (pipe direto PNG→ffmpeg), tornar o motor 3D
parametrizável por episódio (sem lógica hardcoded do ep001), automatizar a timeline pela duração da
narração e criar o fluxo de fontes confiáveis (descoberta em portais + validação contra a fonte primária).

### O que foi feito (e como)

1. **Render 3D em GPU real + pipe direto (`pipeline/render_frames.py`):**
   - Novos parâmetros: `--backend gpu|swiftshader`, `--angle d3d11|gl|vulkan`, `--modo video|frames`.
   - Padrão em `config/canal.json` → `motor3d`: `backend_padrao: "gpu"`, `gpu_angle: "d3d11"`,
     `modo_gravacao: "video"`, `captura_png_rapida: true`.
   - Flags do Chromium para GPU real (adicionadas em `args_gpu` da config):
     `--enable-gpu --enable-webgl --ignore-gpu-blocklist --use-gl=angle --use-angle=d3d11
      --enable-gpu-rasterization --disable-software-rasterizer`.
     (A alternativa `--use-angle=gl` e `--use-angle=vulkan` também foi medida no benchmark; `d3d11`
     ficou como padrão por estabilidade.)
   - **Captura rápida via CDP:** em vez de `page.screenshot()` (~210–424 ms/quadro), usa-se
     `Page.captureScreenshot` com `optimizeForSpeed=true` (~52 ms/quadro em GPU), PNG sem perda.
     O resultado continua independente da velocidade da máquina (tempo fixo por quadro).
   - **Pipe direto para o ffmpeg:** cada quadro é capturado em PNG na memória e escrito no `stdin` de
     um processo ffmpeg (`-f image2pipe -vcodec png -framerate 30 -i -` → `libx264 preset medium
     CRF 16 yuv420p`), gerando `clipes_3d/3d_<shot>.mp4`. Nenhum PNG vai para o disco no modo padrão.
   - `--backend swiftshader` continua disponível como referência bit a bit do piloto (reproduz o
     `final.mp4` aprovado exatamente).

2. **Motor 3D parametrizável (`motor3d/cena.js`):**
   - Cada cena 3D do `roteiro.json` pode trazer um bloco `"motor"` com:
     - `universo.corpo_central` / `universo.satelite`: `textura` (`terra`|`lua`|`cor`), `cor`, `escala`,
       `rot_base`, `rot_vel`, `inclinacao`, `contorno_cor`;
     - `universo.orbita`: `R` (raio), `centro` [x,y,z], `e2` (segundo eixo da elipse; e1 = (1,0,0)),
       `theta_inicio`, `theta_vel`, `cor` (número 0xRRGGBB ou CSS), `opacidade`;
     - `universo.camera`: `pos_ini`/`pos_fim`, `look_ini`/`look_fim` (dolly suave entre os extremos);
     - `universo.setas.velocidade` / `.gravidade`: `visivel`, `comp` (comprimento), `esp` (espessura),
       `cor` [r,g,b] em HDR linear (>1 brilha no bloom); `pulso_amp`, `pulso_freq` (pulso da gravidade);
     - `universo.rastro`: `n` (pontos), `dt` (s), `cor` HDR, `opacidade`;
     - `overlay.modo`: `"legenda"` (pill na base com `chamada`) | `"banner"` (frase final grande com
       `textos.final`/`final_html`) | `"limpo"` | `null` (automático: banner se houver `final`, senão
       legenda se houver `chamada`/`textos.legenda`, senão limpo);
     - `overlay.legenda_janela`: `[t_entra, t_sai|null, fade]`; `overlay.banner_t_inicio` (também aceita
       `textos.banner_t_inicio` do episódio);
     - `anotacoes[]`: etiquetas flutuantes ancoradas nas setas (`classe` `vel`/`grav`, `texto`,
       `direcao`, `extra`, `dy`, `t_in`, `fade_in`, `t_out`, `fade_out`, `cor`).
   - Padrões em `BASE_GENERICO` (cena.js); shots `"A"`/`"B"` **sem** bloco `motor` usam os valores
     legados do ep001 (`LEGADO`) — reproduzindo o piloto bit a bit em SwiftShader. Em episódios novos,
     começar os shots em `"C"`, `"D"`, `"E"`...
   - Textos (`titulo`, `titulo_html`, `chamada`, `textos.tarja/rodape/final/final_html`,
     `legenda_numeros`) e `numeros_animados[]` (rótulo, valor, sufixo, casas, t_inicio/t_fim, classe/cor)
     continuam fora de `motor`, direto na cena.
   - Validado em dois episódios sintéticos temporários (criados e removidos): 4 cenas novas C/D/E com
     órbita, câmera, overlay e anotações **só por JSON, sem editar JS**, renderizadas em GPU+pipe e
     montadas com QC OK; também um clipe H3 como primeira cena.

3. **Timeline guiada pela narração (`pipeline/timeline.py`, integrado ao `gerar_audio.py`):**
   - `roteiro.json` com `"timeline": {"modo": "narracao", ...}` → `gerar_audio.py` mede os MP3 do TTS e
     recalcula: cena 3D ganha duração = última fala + `pos_roll_s` (mínimo `duracao_min_3d_s`),
     arredondada **para cima** em quadros; cena H3 usa `duracao_s` (ou a duração medida do clipe via
     ffprobe); falas posicionadas com `pre_roll_s` (3D) / `offset_h3_s` (H3) e `pausa_entre_falas_s`.
   - Se a fala não couber na cena (tolerância `tolerancia_s` 0,02), erro claro com o nome da cena.
   - `gerar_audio.py` regrava `roteiro.json` (com `inicio_s`, `fim_s`, `duracao_s`, `frames` de cada cena
     e `inicio_s` de cada fala) e grava `timeline.json` com o resumo. CLI avulsa:
     `py pipeline\timeline.py --episodio <ep> [--forcar] [--sem-gravar]`.
   - Tempos de overlay dentro da cena (cards `t_inicio`/`t_fim`, anotações, `banner_t_inicio`) continuam
     manuais em segundos — revisar com `--teste` quando o TTS mudar a duração da cena.
   - Modo `"manual"` (ou ausência de `timeline`): nada é recalculado — é o caso do piloto ep001.

4. **Fontes confiáveis (`pipeline/fontes.py` + `config/fontes_portais.json`):**
   - `config/fontes_portais.json`: feeds de descoberta testados em 29/12/2026 — ScienceDaily (OK, XML
     tem comentário inválido após `</rss>`, o parser corta no fechamento da raiz), Phys.org (OK),
     Agência FAPESP (feed válido, 0 itens no teste), NASA Breaking News (OK); **EurekAlert! desativado**
     (RSS HTTP 404 em 29/12/2026; usar busca manual em eurekalert.org/news-releases/browse). Primárias:
     PubMed/NCBI E-utilities (esearch + esummary), Our World in Data, DOI.org.
   - Subcomandos: `feeds` (lista itens recentes com filtro por palavras e limite), `pubmed` (busca de
     artigos indexados: PMID, título, revista, data, DOI), `iniciar` (cria `fontes.json` modelo no
     episódio), `validar` (campos obrigatórios, ids únicos, citação de fontes existentes, status,
     unidades; `--checar-urls` testa o HTTP de cada fonte; grava `validacao_fontes.json`).
   - Regra editorial: o feed é **pista**; cada afirmação/número do vídeo precisa ser conferido na fonte
     primária/oficial e registrado em `episodios/<ep>/fontes.json` com URL, data de acesso e status
     (`verificado` | `a_revisar` | `descartado`). Download com fallback para `curl.exe` quando o TLS do
     Python falhar (armazém de certificados do Windows).
   - No ep001: A1–A3 `verificado` (NASA Science "Moon Facts" e NASA NSSDC "Moon Fact Sheet"); A4
     `a_revisar` — o card "queda em direção à Terra: 1,5 mm/s" do piloto mistura distância no 1º segundo
     com velocidade (valor derivado correto: a = v²/R = 2,72 mm/s² → queda de ½·a·t² ≈ **1,4 mm** no 1º
     segundo; a lição está no guia editorial, seção 3). O piloto **não foi alterado**.

5. **Guia editorial (`docs/GUIA_EDITORIAL.md`):**
   - Estrutura do episódio longo (7–10 min) em 5 blocos: **Gancho** (0:00–0:30; o melhor clipe H3
     começa em 0:00, nos primeiros 5 s; sem vinheta; a imagem H3 funciona no mudo), **Contexto**
     (0:30–2:00), **Mecanismo/dados em 3D** (2:00–6:00; coração do vídeo; cada número novo com fonte),
     **Virada** (6:00–8:00; 1–2 clipes H3 no ponto de surpresa), **Conclusão + gancho de comentários**
     (8:00–10:00; resumo em 3 frases + pergunta).
   - Regras de variação (não repetir abertura/metáfora/paleta/ordem), checklist de checagem e
     arredondamento (duas leituras: conteúdo × fontes; consistência card × narração × legenda),
     orçamento de H3 (3–5 clipes num episódio de 7–10 min ≈ 13–22 min de máquina), campos do bloco
     `motor`, modo timeline `narracao` e fluxo de produção completo.
   - Modelos válidos em `docs/exemplos/`: `roteiro_episodio_narracao.json` (8 cenas cobrindo os 5
     blocos) e `fontes.json` (com fontes reais da NASA, válido no `fontes.py validar`).

6. **Documentação e manifestos:**
   - `README.md` atualizado (render GPU+pipe como padrão, motor parametrizável, timeline, fontes,
     produção de episódio novo, ambiente); `docs/README.md` e `docs/benchmarks/RESULTADOS.md`.
   - `MANIFEST_SHA256_passo2.txt` com os hashes dos arquivos novos/alterados e do ambiente.
   - Benchmark reprodutível: `pipeline/benchmark_gpu.py --episodio <ep> --shot A --frames 45`.

### Como foi validado (resultados medidos)

| Verificação | Como | Resultado |
|---|---|---|
| Benchmark por quadro (45 quadros, shot A) | `benchmark_gpu.py` (5 backends, `docs/benchmarks/RESULTADOS.md`) | SwiftShader 267,16 ms/quadro (3,74 fps); **GPU D3D11 52,03 ms (19,22 fps)**; GPU GL 44,02 ms (22,72 fps); GPU Vulkan 44,31 ms (22,57 fps) |
| Ep001 completo em GPU+pipe (padrão) | `render_frames.py --backend gpu` em pasta temporária | **22,23 s** (A 10,83 s / 19,38 fps; B 10,25 s / 20,50 fps) + montagem 1,29 s; final 34,05 MB, **QC OK**; determinismo: shot A repetido gerou MP4 byte a byte igual (`774C3A73…F7C3C`) |
| Ep001 completo em SwiftShader+pipe | idem com `--backend swiftshader` | 116,97 s; final SHA256 `243A2E9A…783EC` — **idêntico ao aprovado**; áudio AAC bit a bit idêntico nos dois backends |
| Ganho do render 3D | comparação | **5,26×** (SwiftShader→GPU em pipe); **7,6×** contra o piloto (169,05 s gravando 420 PNGs) — sem nenhum PNG em disco |
| Fidelidade GPU × SwiftShader | amostra do quadro t=1,0 s, comparação por pixel | diferença média 3,05/255; 98 px (0,011%) acima de 60/255 (bordas finas: órbita, rastro, contornos, texto); lado a lado visualmente indistinguíveis. SwiftShader continua a referência bit a bit |
| Regressão do piloto com o `cena.js` novo | modo `frames` em SwiftShader | **420/420 quadros com pixels idênticos** aos de referência (0 pixels diferentes; bytes do PNG diferem por compressão, pixels iguais) |
| Motor parametrizável (episódios sintéticos) | 2 episódios temporários com cenas C/D/E novas + 1 H3 inicial, removidos depois | render GPU+pipe e montagem OK, QC OK; tudo só por JSON (sem editar JS) |
| Timeline `narracao` | episódios sintéticos | durações calculadas pelas falas, arredondadas para cima em quadros; erro claro quando a fala não cabe; piloto (modo manual) não é tocado |
| Fontes | `fontes.py feeds`/`pubmed`/`validar --checar-urls` | 4 feeds OK (EurekAlert! 404 → desativado); ep001 validar: OK, 0 erros, 1 aviso (A4 `a_revisar`), URLs HTTP 200 |
| Revalidação do pipeline (29/12/2026 ~15:20) | `gerar_audio.py --sem-tts`, `render_frames.py` GPU+pipe, `montar_final.py`, `qc_final.py` em pasta temporária (`%TEMP%\canal2_passo2_validacao`) | durações das falas medidas iguais (6,744/5,880/5,808 s); render 22,85 s (A 18,42 fps / B 20,47 fps); montagem 1,25 s sem reencode; QC **OK** (1280×720, 30 fps, 600 quadros, −19,8/−4,2 dB); `final.mp4` aprovado **não tocado** (`243A…83EC`) |
| Ambiente preservado | SHA256/mtimes | `wgp_config.json` do Pinokio intacto (`0919CF…E806`); `gen_test.py` = original (`3FEA3E…CD08D`) |

**Tamanho do projeto após o Passo 2:** ~449 MB (354,7 MB de PNGs de `frames/` do ep001, preservados
como referência; 26,2 MB de `node_modules/`; `assets/` vazio).

### Hashes principais (lista completa em `MANIFEST_SHA256_passo2.txt`)

| Arquivo | SHA256 |
|---|---|
| `episodios/ep001_por_que_a_lua_nao_cai/final.mp4` (intocado) | `243A2E9A95334E4750CACE5744CD2035E3AD3DBE2452FFC2942F89F8D80783EC` |
| `motor3d/cena.js` (parametrizado) | ver `MANIFEST_SHA256_passo2.txt` |
| `pipeline/render_frames.py` (GPU+pipe) | ver `MANIFEST_SHA256_passo2.txt` |
| `pipeline/timeline.py` (novo) | ver `MANIFEST_SHA256_passo2.txt` |
| `pipeline/fontes.py` (novo) | ver `MANIFEST_SHA256_passo2.txt` |
| `pipeline/benchmark_gpu.py` (novo) | ver `MANIFEST_SHA256_passo2.txt` |

### Estado do projeto depois do Passo 2

- **Produção normal** de um episódio novo = `fontes.py` (descobrir/validar) → `roteiro.json` com bloco
  `motor` + `timeline.modo: "narracao"` → `gerar_h3.py` (clipes uau, ~4,4 min cada) → `gerar_audio.py`
  (TTS + música + timeline automática) → `render_frames.py --teste` (inspeção visual) →
  `render_frames.py` (GPU+pipe → `clipes_3d/*.mp4`) → `montar_final.py` → `qc_final.py`.
- **Custo estimado** de um episódio de 8 min: ~20–24 min de máquina, dominado pelo H3 (render 3D ≈ 8,5 min
  em GPU; áudio 1–2 min; montagem 10–30 s).
- **Referência bit a bit** do piloto: `--backend swiftshader` (ou `--modo frames`), reproduz o
  `final.mp4` aprovado.
- **Limitações que continuam:** o motor 3D ainda só tem "corpo central + satélite em órbita + setas +
  rastro + anotações/cards" (sem gráficos, comparações de escala, linha do tempo, quiz ou cartela de
  fontes); sem legendas `.srt` e thumbnail no pipeline; `gerar_h3.py` ainda não foi executado de ponta a
  ponta (validar no primeiro clipe novo); edge-tts é serviço não oficial (decidir voz para monetização);
  GPU × SwiftShader não é bit a bit (decidir se importa para publicação); o card A4 do ep001 tem a
  imprecisão de unidade registrada (corrigir em futura regravação).

### Pendências / próximos passos (proposto para o Passo 3)

1. **Ep001 completo (7–10 min)** ou primeiro episódio novo: pesquisa com `fontes.json`, roteiro de
   ~1.100–1.650 palavras, 5 blocos, 3–5 clipes H3 (o melhor no gancho), narração, legendas `.srt`,
   thumbnail e cartela de fontes; cronometrar para calibrar o custo real.
2. **Componentes 3D genéricos:** gráfico de barras, comparação de escala, linha do tempo, contador,
   quiz, cartela de fontes, texturas próprias, mais de um satélite por cena.
3. **Legendas `.srt`** geradas a partir das falas/durações da timeline + thumbnail no pipeline.
4. **Validar `gerar_h3.py` de ponta a ponta** no primeiro clipe novo (registrar tempos/VRAM).
5. **Decisões de publicação:** voz/TTS com licença comercial (monetização) e 1080p/24–30 fps.
6. **Limpeza opcional** de `frames/` do ep001 (354,7 MB) após aprovação de cada episódio.

---

## Passo 3 — Primeiro episódio longo (ep002): 3 clipes H3, montagem e QC (30/12/2026)

### Objetivo

Finalizar o primeiro episódio longo do canal, `episodios/ep002` — tema A, "E se a água dos seus oceanos não
veio daqui? O segredo guardado nas rochas da Apollo" — gerando os 3 clipes MiniMax H3 que faltavam (gancho e
virada), montando o `final.mp4` com os 6 shots 3D já renderizados em GPU e validando o resultado (QC técnico,
conferência visual dos H3 e dos cards, revalidação das fontes). Nada do piloto ep001 foi alterado.

Estado herdado (feito antes deste passo, não refeito): `roteiro.json` com 5 blocos, 9 cenas e 17 falas em modo
timeline `narracao`; 17 MP3 + música; `fontes.json` com 7 fontes e 11 afirmações; render 3D completo dos shots
C–H em `clipes_3d/` (374,55 s de máquina); tempos de overlay dos cards já ajustados ao TTS.

### O que foi feito (e como)

1. **Diagnóstico do erro de memória do H3 (sem tocar no pagefile):** a tentativa anterior falhou com
   `[WinError 1455] O arquivo de paginação é muito pequeno` porque o processo `basalt` (Caldera) reservava ~27 GB
   de commit. Na retomada, o `basalt` **não estava rodando** (memória física livre ~26 GB de 32 GB; pagefile único
   `C:\pagefile.sys` 32 GB fixo; registro `PagingFiles` inalterado). Com o commit livre, a elevação do pagefile
   (arquivos `episodios/ep002/elevar_pagefile.ps1/.bat`, preparados para aprovação manual via UAC) **não foi
   necessária** — nenhum registro do Windows foi alterado e nenhum pagefile em D: foi criado.
2. **3 clipes H3 gerados e validados de ponta a ponta** (`gerar_h3.py`, que até o Passo 2 nunca tinha sido
   executado de verdade — agora validado):
   `py pipeline/gerar_h3.py --episodio ep002 --settings clipes_h3\h3_settings.json --tag CANAL2_H3_GANCHO --nome-saida h3_gancho.mp4`
   (e equivalentes com `h3_settings2.json`/`CANAL2_H3_VIRADA`/`h3_virada.mp4` e
   `h3_settings3.json`/`CANAL2_H3_VIRADA2`/`h3_virada2.mp4`). Tags distintas por clipe (em vez da tag única
   `CANAL2_H3` do piloto) para preservar a telemetria dos 3 clipes, já que cada execução sobrescreve
   `h3_wallclock.txt`/`h3_stdout.log`. Resultados (ffprobe): `h3_gancho.mp4` e `h3_virada.mp4` com 158 quadros
   @24 fps (6,583 s de vídeo; contêiner 6,683 s), `h3_virada2.mp4` com 124 quadros @24 fps (5,167 s).
   Tempos: gancho 246,6 s de parede (207,3 s submit→MP4), virada 222,4 s (203,2 s), virada2 178,0 s (160,4 s);
   pico de VRAM reservada 3.374 MB nos três; áudio nativo descartado na montagem, como sempre.
3. **Ajuste de duração da cena `virada_h3b` (5,167 s em vez de 6,0 s):** o `h3_settings3.json` estava com
   `"video_length": "5s"`, então o clipe saiu com 124 quadros (5,167 s a 24 fps = 155 quadros a 30 fps), mas o
   roteiro pedia `duracao_s: 6.0` (180 quadros). Montar assim dessincronizaria tudo a partir da virada em ~0,83 s
   (o segmento renderizaria só 155 quadros e o áudio continuaria na timeline de 6,0 s). Em vez de regravar o H3
   (~3 min), ajustei `duracao_s` para **5,166667** no `roteiro.json` e rodei
   `py pipeline/gerar_audio.py --episodio ep002 --sem-tts`, que recalculou a timeline (total **342,933 s**,
   10.288 quadros; `conclusao_3d` e as falas f1/f2 deslocam −0,833 s; os shots 3D não mudaram, então **nenhum
   re-render foi necessário** — os tempos de overlay são relativos à cena). A fala v4 (4,128 s) cabe na cena.
   Backup do roteiro anterior em `%TEMP%\canal2_passo3\roteiro_backup_passo3.json` (temporário).
4. **Correção no `montar_final.py` (remoção do `-shortest`):** a primeira montagem gerou 10.286 quadros em vez
   dos 10.288 esperados e o QC falhou só nisso. Diagnóstico: todos os segmentos somam exatos 10.288 quadros
   (conferido com ffprobe e com um concat isolado), mas o `-shortest` do mux final descartava os últimos quadros
   de vídeo quando o fluxo de áudio terminava primeiro no nível de pacote. Como o áudio já sai do filtro cortado
   em `duracao_video` (`atrim`) e o vídeo concatenado soma exatamente `duracao_video`, o `-shortest` é redundante:
   foi removido (com comentário no código). **Efeito colateral conhecido e aceito:** re-renderizar o ep001 com o
   pipeline corrigido agora produz **601 quadros** (o aprovado tem 600, porque o `-shortest` derrubava o último
   quadro do piloto: 601→600) — conteúdo idêntico, QC OK, mas o hash do re-render (`45D85AD2…2E7A`) não é mais
   bit a bit igual ao aprovado. O arquivo aprovado em si **não foi tocado** (`243A2E9A…783EC` continua). As
   afirmações "bit a bit" das seções dos Passos 1–2 descrevem o comportamento com a versão antiga do script.
5. **Montagem e QC:** `py pipeline/montar_final.py --episodio ep002` (segmentos 3D usados sem reencode dos
   `clipes_3d/*.mp4`; 3 segmentos H3 recodificados para 1280×720/30 fps) em **7,09 s** de etapas medidas;
   `py pipeline/qc_final.py --episodio ep002` → **QC OK** (ver tabela abaixo).
6. **Correção no `consolidar_tempos.py` (agregação de vários clipes H3):** com 3 clipes, a seção `h3` do
   `tempos.json` misturava telemetrias diferentes (wallclock da última execução com o summary do primeiro clipe).
   Agora, com mais de 1 MP4, os tempos são agregados de todos os `*_summary.json` com sucesso (soma de
   `elapsed_total_s`/`elapsed_submit_to_done_s`, VRAM máxima entre os `*_mem.csv`, `n_clipes_ok`); com 1 clipe a
   saída continua idêntica à anterior (piloto). Rodado de novo para gerar o `tempos.json` do ep002.
7. **Conferência final:** quadros extraídos do `final.mp4` em 1 s, 3 s (gancho H3), 10 s, 32 s, 100 s, 215 s,
   261 s (virada H3 = impacto), 275 s, 301 s (virada2 H3 = Lua se formando) e 315 s (conclusão) — os 3 clipes H3
   estão nos pontos certos (0:00, 258,7 s ≈ 4:19 e 298,7 s ≈ 4:59, conforme a timeline recalculada) e os cards
   (`numeros_animados`) aparecem dentro das falas correspondentes (conferido cruzando `t_inicio`/`t_fim` absolutos
   com os intervalos das falas). Nenhum card precisou de ajuste, então não houve re-render. E
   `py pipeline/fontes.py validar --episodio ep002 --checar-urls` foi rodado de novo (OK).
8. **Documentação:** esta seção, o "Histórico rápido" atualizado e `MANIFEST_SHA256_passo3.txt`.

### Como foi validado (resultados medidos)

| Verificação | Como | Resultado |
|---|---|---|
| Clipes H3 (3×) | `gerar_h3.py` + ffprobe | exit 0 nos três; gancho 246,6 s / virada 222,4 s / virada2 178,0 s de parede; 864×480 @24 fps, 158/158/124 quadros; VRAM pico 3.374 MB; `wgp_config.json` inalterado antes/depois (o wrapper registra o hash) |
| Timeline recalculada | `gerar_audio.py --sem-tts` após ajuste da `virada_h3b` | total **342,933 s**, 10.288 quadros (5:43); falas medidas iguais às anteriores (nenhum MP3 regerado) |
| Montagem | `montar_final.py --episodio ep002` | 7,09 s de etapas; 3D sem reencode; final 182,99 MB |
| QC técnico | `qc_final.py --episodio ep002` | **QC OK** — 1280×720, 30 fps, H.264 High yuv420p, **10.288 quadros**, vídeo 342,933 s = contêiner 342,933 s, AAC 44,1 kHz, −19,9 dB médio / −3,0 dB pico, 4.268,9 kbps |
| Regressão do ep001 com o mux corrigido | `montar_final.py` em pasta temporária reutilizando os `clipes_3d` SwiftShader do Passo 2 | QC OK, **601 quadros** (o aprovado tem 600 pelo `-shortest` antigo); hash do re-render `45D85AD2…2E7A` ≠ aprovado; aprovado **intocado** (`243A2E9A…783EC`) |
| Conferência visual | 10 quadros extraídos do final | H3 nos três pontos (meteoritos+Lua no gancho; colisão planeta-Terra a 4:19; detritos formando a Lua a 4:59); cards em sincronia com as falas; visual 3D cartoon consistente |
| Fontes | `fontes.py validar --episodio ep002 --checar-urls` | **OK** — 7 fontes, 11 afirmações, 0 erros; avisos: A11 `a_revisar` e DOI F2/AGU HTTP 403 (bloqueio de acesso, já conhecido); demais URLs HTTP 200/203 |
| Piloto e ambiente preservados | SHA256 | ep001 `final.mp4` `243A2E9A…783EC` e `roteiro.json` `7B0E3F0B…CCED` iguais; `wgp_config.json` `0919CF48…E806` (mtime 25/12/2026 19:23:10) |

**Tempos de máquina do ep002 (medidos):** áudio ~1,9 s (medição; o TTS original foi da sessão anterior) + render
3D **374,55 s** + H3 **610,8 s** de processo (570,9 s submit→MP4; 647,0 s de parede somada das 3 execuções) +
montagem 7,09 s = **soma em série ≈ 994 s (~16,6 min)** em `tempos.json` (o campo "parede" mistura dias
diferentes, por isso o valor absoluto de relógio não vale aqui). Estimativa do handoff era ~21–23 min; o realizado
ficou abaixo porque o `basalt` estava fechado e sem re-render.

### Arquivos e hashes relevantes (lista completa em `MANIFEST_SHA256_passo3.txt`)

| Arquivo | SHA256 |
|---|---|
| `episodios/ep002/final.mp4` | `1F8CB68DA309FDB86FDF431DC8F00485954484E1D1D1CEC8F53B490D0026D05D` |
| `episodios/ep002/roteiro.json` (após ajuste da `virada_h3b` + timeline) | `A8C4E227A9BD0B86D0A5E51F707AB9A72247ACE002C32F42B66F1F71F436DBA5` |
| `episodios/ep002/clipes_h3/h3_gancho.mp4` | `F4778A647F469DFECA4C7854CB96D32A2C80295FF62AD3F7DD4505BF5285F03B` |
| `episodios/ep002/clipes_h3/h3_virada.mp4` | `D76E43214248009D17874D69B364813383951D2310D90CCD3364E2B05065E4DA` |
| `episodios/ep002/clipes_h3/h3_virada2.mp4` | `132E37F54C95EC9D221C62E93FF3BA8DAD5E4F22B0BA62B78BA36C1369A122BF` |
| `episodios/ep001_por_que_a_lua_nao_cai/final.mp4` (intocado) | `243A2E9A95334E4750CACE5744CD2035E3AD3DBE2452FFC2942F89F8D80783EC` |

### Decisões, problemas e pendências

- **Pagefile não foi alterado:** a solução do D: (UAC) ficou preparada em `elevar_pagefile.ps1/.bat` mas não foi
  executada — bastou o `basalt` estar fechado. Se ele estiver aberto em outra sessão, fechar o Caldera (ou aplicar
  o pagefile temporário com aprovação) antes de rodar H3. Para reverter um eventual pagefile: registrar de novo
  `C:\pagefile.sys 32768 32768`, reiniciar e apagar `D:\pagefile_ep002.sys`.
- **`montar_final.py` sem `-shortest`:** melhora a exatidão de quadros (ep002) ao custo de o re-render do ep001
  não ser mais bit a bit igual ao aprovado (601 × 600 quadros; o último quadro que o `-shortest` derrubava agora
  fica). Se um dia for preciso reproduzir o hash do piloto, o caminho é o `qc_final`/frames do Passo 1, não o
  mux atual. Vale revisar as menções "bit a bit" do `README.md`/`GUIA_EDITORIAL.md` sobre o SwiftShader+pipe.
- **`h3_settings3.json` continua com `"video_length": "5s"`** — a cena `virada_h3b` está consistente com o clipe
  gerado (5,167 s). Se um novo clipe de 6 s for gerado para essa cena, voltar `duracao_s` para 6.0 e recalcular a
  timeline (sem re-render 3D, pois os shots não mudam).
- **Card do delta33S:** no quadro de 215 s o valor ainda está animando (−1,8 em vez do final −2,8 a −0,1 ‰) e o
  sufixo "(‰)" encosta na borda do card — legível, mas vale um respiro maior se o shot F for regravado.
- **Pendências que continuam:** legendas `.srt`, thumbnail e cartela de fontes; voz/TTS para monetização;
  componentes 3D genéricos; decisão sobre publicar o ep002 (duração real 5:43, abaixo da meta de 7–10 min do
  formato — o tema/opcional `virada_h3b` e o ritmo das falas explicam); limpeza opcional de `clipes_3d/`/
  `frames/_teste` do ep002 após aprovação (156,7 MB de MP4s 3D).

---

## Passo 4 — Correção anti-loop de todo o pipeline (30/12/2026)

### Objetivo

Atender ao pedido do usuário após ver o ep002: o vídeo passava vários minutos na mesma animação 2D/3D da Lua
orbitando a Terra, com cards demais na tela e poucos momentos visuais. A correção é **estrutural do pipeline**
(vale para todos os próximos vídeos), não um remendo no ep002 — que **não foi regravado** neste passo.

### O que foi feito (e como)

1. **Motor 3D com tipos de cena (`motor3d/cena.js`):** novo campo `motor.tipo` com três cenários:
   - `"orbita"` — comportamento original (corpo central + satélite + setas + rastro), **intocado**;
   - `"superficie"` — chão lunar (esfera achatada com textura da Lua), planeta no céu, até 3 astronautas
     (capacete com visor dourado, mochila, aceno opcional determinístico), bandeira do canal, módulo pousado;
     parâmetros `superficie.{ceu,astronautas[],bandeira,modulo,camera}`;
   - `"descida"` — módulo (corpo dourado, pernas ligadas aos pés, janela, chama HDR) desce de `modulo_ini`
     a `modulo_fim` até `t_pouso` (padrão: 55% da cena), com poeira irradiando após o toque;
     parâmetros `descida.{modulo_ini,modulo_fim,t_pouso,escala,ceu_visivel,camera}`.
   Nos tipos novos as setas somem e as anotações ancoram no 1º astronauta/módulo. Amostras em
   `docs/exemplos/amostras_tipos/` (superfície com 2 astronautas acenando; módulo já pousado).
2. **Validador editorial `pipeline/revisar_roteiro.py`** (novo): roda antes do render e aponta —
   primeira cena não-H3 (erro), cards sobrepostos (erro), tipo desconhecido (erro); 3+ cenas 3D seguidas do
   mesmo tipo (loop), `motor.tipo` ausente, cena >45 s com poucos eventos visuais, >2 cards/cena, card >8 s,
   H3 <8% da duração, bloco só com órbita (avisos). Uso: `py pipeline/revisar_roteiro.py --episodio <ep> [--estrito] [--json <saida>]`.
3. **Guia editorial (`docs/GUIA_EDITORIAL.md`):** seção de regras anti-loop na estrutura (nunca 3 cenas do mesmo
   tipo; momento narrado como evento/lugar/pessoa vira imagem própria — ex. descida H3 da Apollo seguida de cena
   `superficie` com astronautas, em vez da órbita de fundo; máx. 2 cards/cena, ≤8 s, nunca sobrepostos);
   H3 também nos picos visuais da narrativa (referência ≥8%); tabela de campos dos tipos novos na seção 6;
   etapa `revisar_roteiro.py` no fluxo da seção 7.
4. **Modelo de roteiro (`docs/exemplos/roteiro_episodio_narracao.json`):** tipos declarados em todas as cenas —
   `contexto_3d` e `conclusao_3d` viraram `superficie`, `mecanismo_2` virou `descida`, demais `orbita` explícito;
   `_nota` atualizada com as regras.
5. **Ajuste de legibilidade de cards (`cena.js`):** valor com mais de 12 caracteres renderiza em fonte menor
   (31 px) para caber no card (caso do delta33S do ep002).
6. **`README.md`:** entrada do `revisar_roteiro.py` na árvore e parágrafo dos tipos de cena na seção do motor.

### Como foi validado (resultados medidos)

| Verificação | Como | Resultado |
|---|---|---|
| Tipos novos | episódio sintético temporário `_teste_passo4_tipos` (shots I=`superficie` com 2 astronautas/bandeira/módulo, J=`descida` com pouso em t=7 s), `render_frames.py --teste` em GPU | renderizou sem erros após corrigir visor dentro do capacete e pernas do módulo desconectadas; inspeção visual OK (amostras arquivadas em `docs/exemplos/amostras_tipos/`); sintético removido depois |
| Regressão do piloto | SwiftShader `--modo frames` completo com o `cena.js` novo, comparação por pixel com os 420 PNGs de referência | **420/420 quadros, 0 pixels diferentes** (387.072.000 px) — o caminho `orbita` legado não mudou |
| Validador no ep002 | `revisar_roteiro.py --episodio ep002` (diagnóstico) | reprova exatamente os problemas relatados: loop `contexto_3d→mecanismo_1→mecanismo_2`, `mecanismo_1` com 116 s e só 2 eventos visuais, `contexto_3d` com 3 cards, H3 com 5,0% — 0 problemas formais, 13 avisos |
| Validador no modelo | `revisar()` sobre `docs/exemplos/roteiro_episodio_narracao.json` + `aplicar_timeline` com falas de 3 s | **0 problemas, 0 avisos**; timeline do modelo continua válida (53,067 s) |
| Validador no ep001 | execução no piloto | aponta o legado (abre em 3D, sem H3 no gancho) — esperado: o piloto é anterior às regras e fica isento (não usar o validador como gate nele) |

### Decisões, problemas e pendências

- **O ep002 não foi regravado** (pedido explícito: correção para os próximos vídeos). Um ep002 v2, se aprovado,
  trocaria p.ex. `contexto_3d` (órbita de 65 s) por H3 da descida da Apollo + cena `superficie` com astronautas,
  dividiria `mecanismo_1` (116 s) e reduziria os cards — custo estimado: 1–2 clipes H3 novos (~4 min cada) +
  re-render dos shots alterados. Aguardando decisão do usuário.
- Astronautas são bonecos toon simples (primitivas), sem rig de animação além de aceno/balanço; poses mais
  elaboradas (caminhando, coletando amostras) ficam para um próximo passo do motor, junto com outros ambientes.
- O validador é consultivo por padrão (avisos não reprovam); `--estrito` pode ser adotado quando o fluxo amadurecer.

---

## Passo 5 — Padrão de cortes rápidos, ângulos, interface limpa e upgrade gráfico (30/12/2026)

### Objetivo

Aplicar como regra permanente (todos os episódios) o padrão pedido pelo usuário para eliminar o tédio visual:
cortes rápidos com intercalação H3↔3D, ângulos variados, no máximo 1 dado em destaque por vez, upgrade gráfico do
motor Three.js (Fresnel/atmosfera, sombras suaves, câmera orgânica, relevo, partículas) e narrativa de alta
retenção (hook 0–3 s, open loops, linguagem direta). Validar refazendo o piloto da Lua nesse padrão.

### O que foi feito (e como)

1. **Motor (`motor3d/cena.js`) — padrão visual novo, ligado por padrão:**
   - **Fresnel/rim + atmosfera:** casca aditiva com shader Fresnel nas esferas; Terra usa `atmosfera`
     (cor azul, intensidade/escala configuráveis, padrão 0,85/1,14 após ajuste visual), Lua só o rim sutil do
     `fresnel`. Campos `fresnel{visivel,intensidade,cor}`, `atmosfera{visivel,intensidade,cor,escala}`.
   - **Sombras suaves:** `renderer.shadowMap.type = PCFSoftShadowMap`, luz do Sol com sombra configurada;
     astronautas/módulo/bandeira projetam e o chão lunar recebe (só tipos `superficie`/`descida`).
   - **Câmera orgânica:** micro-oscilação amortecida determinística sobre o dolly suavizado (`camera_organica`),
     sem estado entre quadros — continua reproduzível inclusive no `--teste` (que pula tempos).
   - **Relevo:** `normalMap` + `roughnessMap`/`bumpMap` procedurais derivados da luminância das texturas
     `terra`/`lua` (Sobel), para crateras/continentes responderem à luz.
   - **Partículas:** poeira estelar/micrometeoritos ambientes em deriva determinística (`particulas{visivel,velocidade}`).
   - **Presets de ângulo:** `motor.angulo` = `aberto` | `close` | `rasante` | `primeira_pessoa` (só `orbita`:
     câmera colada/recuada junto ao satélite olhando o centro), mesclados antes do `motor` da cena.
   - **Cards que somem:** com `cards_desaparecer` (padrão), o card faz fade+scale-out logo após `t_fim` — antes
     ficava na tela até o fim da cena.
   - **Legado preservado:** shots `A`/`B` sem `motor` (piloto ep001) desligam fresnel/atmosfera/partículas/câmera
     orgânica/cards que somem e o relevo — ver regressão abaixo.
2. **Validador (`pipeline/revisar_roteiro.py`) endurecido:** plano >20 s reprova e >8 s avisa; >1 card/cena avisa
   ("regra de ouro: 1 dado por vez"); card fora do intervalo das falas da cena avisa; loop agora conta o par
   (tipo, ângulo) — mesma órbita em ângulos diferentes não é o mesmo plano parado.
3. **Guia editorial:** nova subseção "Padrão de montagem, visual e narrativa (Passo 5 — permanente)" na seção 1
   (cortes de 3–4 s alvo, H3 de 2–4 s em evento épico/humano seguido de ângulo 3D novo, hook 0–3 s, open loops,
   linguagem direta) e campos novos na tabela da seção 6.
4. **Piloto refeito — `episodios/ep001_v2_por_que_a_lua_nao_cai_refeito/`** (o `ep001` aprovado **não foi tocado**;
   é a referência bit a bit): `gerar_roteiro.py` novo com 6 falas curtas e planos de 4,0–6,6 s —
   H3 de abertura (clipe `h3_lua_orbita.mp4` do piloto reaproveitado, 4 s; hook "A Lua está caindo na Terra. Agora,
   neste segundo."), depois 3D em `aberto` → `close` (card 3.679 km/h) → `primeira_pessoa` → `rasante`
   (card corrigido "1,4 mm no 1º segundo", sem "/s") → `aberto` com banner final e pergunta aberta no fim.
   `fontes.json` novo (NASA; A2 = velocidade derivada 1,022 km/s → 3.679 km/h `verificado`; A3 = queda derivada
   `a_revisar`, com a derivação). Áudio TTS novo + timeline `narracao` recalculada (32,2 s).
5. **Documentação:** `README.md` (parágrafo do padrão visual) e amostras dos ângulos em
   `docs/exemplos/amostras_tipos/` (`exemplo_primeira_pessoa_E.png`, `exemplo_rasante_F.png`).

### Como foi validado (resultados medidos)

| Verificação | Como | Resultado |
|---|---|---|
| Piloto refeito (ep001_v2) | `gerar_audio.py` (TTS+timeline) → `revisar_roteiro.py` → `render_frames.py` GPU+pipe (44,02 s; 18,5–20,9 fps/shot) → `montar_final.py` (1,2 s) → `qc_final.py` | **QC OK** — 32,2 s, 966 quadros exatos, 53,25 MB, −20,7 dB/−4,5 dB; validador **OK** (1 aviso: só 1 clipe H3, aceitável num piloto de 32 s; participação H3 12,4%) |
| Visual do padrão novo | inspeção de quadros de `--teste` e do final (aberto/close/primeira_pessoa/rasante, cards) | halo Fresnel visível nos dois corpos, ângulos nitidamente diferentes por plano, 1 card por vez sumindo após a fala; ajustes feitos no caminho: atmosfera 1,5→0,85 (era "bolha"), close do shot D com câmera própria (Lua fora do quadro), recuo da `primeira_pessoa`, título do shot F corrigido (era "1,4 mm por segundo") |
| Regressão do ep001 | SwiftShader `--modo frames` completo com o motor novo vs 420 PNGs de referência, por pixel | **420/420, 0 pixels diferentes** — o desligamento do padrão novo no legado A/B funciona |
| Fontes do v2 | `fontes.py validar --checar-urls` | OK — 2 fontes, 3 afirmações, 0 erros (1 aviso: A3 derivada `a_revisar`); URLs HTTP 200 |
| Piloto aprovado preservado | SHA256 antes/depois | `ep001/final.mp4` `243A2E9A…783EC` e `roteiro.json` `7B0E3F0B…CCED` iguais; ep002 também intocado |

### Decisões, problemas e pendências

- **O piloto refeito é um episódio novo (`ep001_v2`)**, não uma sobrescrita do ep001: o aprovado continua sendo a
  referência de reprodução exata e o v2 é o campo de validação do padrão novo (comparar retenção é decisão do usuário).
- **Nenhum H3 novo foi gerado** para o v2 (reaproveitado o clipe do piloto no gancho) — para episódios completos, a
  regra pede H3 de 2–4 s também nos eventos épicos/humano fora do gancho.
- O halo de atmosfera, mesmo reduzido, ainda é estilizado (casca aditiva BackSide); refinamento fino de intensidade
  por episódio fica nos campos `atmosfera`/`fresnel`.
- Próximo passo sugerido (aguardando decisão): aplicar o padrão a um episódio completo novo (7–10 min) ou refazer o
  ep002 como v2 (H3 da descida da Apollo + `superficie` com astronautas, dividir a cena de 116 s, 1 card por cena).

---

## Passo 6 — Arquitetura modular do motor + Loop de 4 Passos (30/12/2026)

### Objetivo

Generalizar o motor Three.js para qualquer tema científico com módulos reutilizáveis (`cenas3d/`), padronizar
look-dev/materiais/iluminação/câmera/pós-processamento por cena no `roteiro.json`, documentar quando usar/evitar
cada técnica, e estruturar o roteiro no "Loop de 4 Passos" (o que está em jogo → grande pergunta → drible →
novo gancho), com H3 sincronizado nos passos de choque. Validar no piloto da Lua (`ep001_v2`) reestruturado.

### O que foi feito (e como)

1. **Módulos novos em `motor3d/cenas3d/`** (importados pelo `cena.js`, que manteve a cena/orquestração):
   - `materiais.js` — Fresnel/Rim aditivo; **PBR** (`MeshStandardMaterial` com albedo/normal/roughness/metalness/AO);
     **SSS aproximado** (`MeshPhysicalMaterial` com transmission+thickness+atenuação avermelhada+sheen — o three.js
     WebGL não tem SSS verdadeiro); **deslocamento de vértice por ruído procedural** determinístico (`onBeforeCompile`,
     uniforme de tempo) para pulso biológico/membranas/ondas.
   - `iluminacao.js` — presets por tema: `cosmico` (idêntico ao piloto), `microscopio` (fundo escuro, luz de corte,
     rim ciano forte, prática magenta), `estudio_tech` (3 pontos, sombras suaves, contraste), `laboratorio` (difusa clara);
     ambiente PMREM (RoomEnvironment) só fora do `cosmico`, para PBR/orgânico refletirem.
   - `cameras.js` — spring determinístico (movido do `cena.js` sem mudar a fórmula), presets de ângulo (movidos) e
     movimentos `flythrough` (olhando à frente + balanço), `orbital_focus` (push-in girando), `cut_zoom` (punch-in rápido).
   - `particulas.js` — fluxo paramétrico determinístico (`deriva`/`chuva`/`dados`, direção/cor/tamanho/velocidade)
     substituindo a poeira ambiente fixa do Passo 5.
2. **Pós-processamento modular no compositor:** ACES + bloom seletivo por threshold (0,9 — só emissivos/HDR brilham,
   antes do OutputPass) + vinheta/grão já eram o padrão; entram **BokehPass (DOF)** com foco automático no sujeito e
   **AfterimagePass (desfoque de movimento)**, ambos opt-in por cena (`motor.pos{...}`, desligados por padrão e
   desligados no legado).
3. **Instâncias:** pedras da `superficie` via `InstancedMesh` (36 rochas, 1 draw call, sombras).
4. **Schema do `roteiro.json`:** `motor.preset_luz`, `motor.material`/`universo.<corpo>.material`
   (`toon|pbr|organico_fresnel`), `motor.deslocamento{amplitude,frequencia,velocidade}`,
   `motor.movimento_camera{flythrough|orbital_focus|cut_zoom}`, `motor.pos{...}`, `particulas{direcao,cor,tamanho,fluxo}`;
   e por cena os campos do loop: `passo_storytelling`, `expectativa_A`, `subversao_B`, `tempo_max_cena_segundos`.
5. **Validador (`revisar_roteiro.py`):** confere o ciclo do Loop de 4 Passos (ordem, recomeço após `novo_gancho`),
   A/B preenchidos no `drible`, H3 só em `o_que_esta_em_jogo`/`drible`, `tempo_max_cena_segundos` (+2 s de tolerância).
6. **Documentação:** `docs/TECNICAS_3D.md` (novo — matriz técnica a técnica: quando usar, quando evitar, onde está
   implementado; inclui o que **não** foi implementado de propósito: reflexo planar/refração de água, luz volumétrica,
   IK e flow map, com o substituto atual de cada um), seção "Loop de 4 Passos" obrigatória no guia, campos novos na
   tabela da seção 6, entrada no `docs/README.md`, e o modelo `docs/exemplos/roteiro_episodio_narracao.json`
   reestruturado no loop (9 cenas, validador limpo).
7. **Piloto v2 no Loop de 4 Passos** (`ep001_v2`, com 1 H3 novo gerado no `drible` — `h3_drible.mp4`, 218,5 s;
   a 1ª tentativa falhou com erro HIP/ROCm transitório na carga do modelo e a repetição funcionou):
   ciclo 1 = H3 `o_que_esta_em_jogo` → 3D `grande_pergunta` → **H3 novo** `drible` (A: "deveria bater nela",
   B: "voa para o lado e a gravidade só curva o voo") → 3D `novo_gancho` (card 3.679 km/h);
   ciclo 2 = `primeira_pessoa` `o_que` (card 1,4 mm) → `rasante` `grande_pergunta` (card 27,3 dias) →
   `aberto` `drible` (banner) → `close` `novo_gancho` (pergunta aos comentários). 8 falas novas (TTS refeito).

### Como foi validado (resultados medidos)

| Verificação | Como | Resultado |
|---|---|---|
| Módulos novos | episódio sintético `_teste_passo6_modulos` (K: `microscopio`+`organico_fresnel`+deslocamento+PBR no satélite+fluxo `dados`+DOF+`orbital_focus`; L: `superficie`+`estudio_tech`+`flythrough`+fluxo `chuva`+desfoque+instâncias), `--teste` GPU | os dois quadros inspecionados OK (célula orgânica com rim e PBR brilhante; estúdio com sombras, pedras instanciadas e prática quente); amostras em `docs/exemplos/amostras_tipos/exemplo_microscopio_K.png` e `exemplo_estudio_L.png`; sintético removido |
| Piloto v2 no loop | `gerar_audio.py` (TTS+timeline 40,333 s) → `revisar_roteiro.py` → render GPU (45,6 s) → montagem → `qc_final.py` → `fontes.py validar` | **QC OK** (1.210 quadros exatos, 55,56 MB, SHA256 `8D45F17A…4FD5A`); validador **limpo, 0 avisos** (H3 22,3%); fontes OK (A3 derivada `a_revisar`); quadro do drible e do card conferidos no final |
| Modelo de roteiro | `revisar()` sobre `docs/exemplos/roteiro_episodio_narracao.json` | **0 problemas, 0 avisos** |
| Regressão do ep001 | SwiftShader `--modo frames` completo com o motor modular vs 420 PNGs de referência, por pixel | **420/420, 0 pixels diferentes** — refatoração preservou o legado (preset `cosmico` idêntico, passes novos desligados, ambiente PMREM só fora do cósmico) |
| Episódios preservados | SHA256 | ep001 `243A2E9A…783EC` intacto; ep002 intocado (o validador agora o reprova pelos planos longos/cards — diagnóstico esperado, nenhuma escrita nele) |

### Decisões, problemas e pendências

- **Não-implementados de propósito** (documentados em `TECNICAS_3D.md`): reflexo planar/refração de água e luz
  volumétrica (sem cena de água/meio ainda), IK (poses procedurais bastam por ora) e flow map (partículas cobrem).
  Ligar tudo por padrão quebraria o visual cartoon e a reprodutibilidade — cada técnica entra por cena, com preset.
- O SSS é **aproximação** (transmissão + sheen + contraluz): funciona sob os presets `microscopio`/`estudio_tech`;
  um SSS real exigiria shader dedicado (wrap lighting + backlight) — trabalho futuro se um tema orgânico pedir.
- A 1ª geração do H3 do drible caiu com `torch.AcceleratorError: CUDA error: invalid argument` (HIP) na carga do
  modelo; repetição imediata funcionou (218,5 s). Sem mudança de settings/seed (9201).
- Próximo passo sugerido: episódio completo novo (7–10 min) já nascendo no Loop de 4 Passos com preset de tema
  (ex.: biologia com `microscopio`+`organico_fresnel`), ou ep002 v2 (Apollo: H3 descida + `superficie`).

---

## Passo 7 — Teste de tema novo: biologia microscópica (`ep003`, 30/12/2026)

### Objetivo

Criar um episódio-teste de tema novo (fora do espaço) para validar a arquitetura modular do Passo 6 na prática:
um glóbulo branco (macrófago) caçando uma bactéria, com preset `microscopio`, materiais orgânico/PBR,
partículas, DOF, movimentos de câmera variados e o Loop de 4 Passos com H3 nos choques.

### O que foi feito (e como)

1. **Pesquisa e fontes** (`episodios/ep003_globulo_branco_cacador/fontes.json`, 3 fontes primárias/institucionais
   com URLs validadas HTTP 200, 0 avisos): StatPearls/NCBI *Phagocytosis* (NBK556043 — partículas >0,5 µm,
   pseudópodes, fagossomo→lisossomo), NCBI *Innate Immunity* (NBK26846 — macrófagos entre os primeiros a
   encontrar micróbios; receptores induzem actina e o englobamento), ASU *Ask a Biologist* (macrófago ~21 µm,
   o maior glóbulo branco). 5 afirmações ligadas às cenas/falas.
2. **Roteiro no Loop de 4 Passos** (`gerar_roteiro.py` novo, 2 ciclos, 8 falas curtas):
   H3 `o_que_esta_em_jogo` ("Uma bactéria invadiu o seu sangue. Agora.") → 3D `grande_pergunta` (`orbital_focus`)
   → **H3 novo** `drible` ("não recebe veneno: abraça inteira e engole viva"; A/B preenchidos) → 3D `novo_gancho`
   (`cut_zoom`+DOF, card 21 µm) → `primeira_pessoa` `o_que` → `rasante` `grande_pergunta` (card 0,5 µm+) →
   `aberto` `drible` (banner) → `close` `novo_gancho` (pergunta aos comentários).
   Cena 3D em tema microscópio: corpo central = glóbulo (`organico_fresnel` #e6e1d4 + deslocamento pulsante),
   satélite = bactéria (`pbr` verde), preset `microscopio`, partículas `fluxo: dados` avermelhadas, seta de
   gravidade desligada (não há gravidade na corrente sanguínea).
3. **Dois clipes H3 novos** (`gerar_h3.py`, seeds 9301/9302): `h3_sangue.mp4` (222,2 s; voo pela corrente
   sanguínea com a bactéria verde ao centro) e `h3_engolida.mp4` (224,0 s; pseudópodes envolvendo a bactéria) —
   ambos conferidos por frame extraído. Um ajuste de timeline no caminho: a fala do drible (5,088 s) estourou a
   cena de 5,0 s; `duracao_s` foi para 5,5 s e a timeline recalculada com `--sem-tts`.
4. **Produção:** `gerar_audio.py` (TTS novo + timeline 41,9 s) → `revisar_roteiro.py` (limpo) →
   `--teste` inspecionado (ajuste de câmera do shot D, que cortava a bactéria) → render GPU+pipe completo
   (49,7 s) → `montar_final.py` → `qc_final.py` → `fontes.py validar --checar-urls` → `consolidar_tempos.py`.
   Amostras em `docs/exemplos/amostras_tipos/ep003_*.png`.
5. **Documentação:** esta seção, histórico rápido e `MANIFEST_SHA256_passo7.txt`.

### Como foi validado (resultados medidos)

| Verificação | Como | Resultado |
|---|---|---|
| Clipes H3 (2×) | `gerar_h3.py` + ffprobe + frame extraído | exit 0 nos dois; 158 quadros @24 fps cada; parede total 446,2 s; visual conferido (hemácias+bactéria; pseudópodes a envolvendo) |
| Roteiro/validador | `revisar_roteiro.py --episodio ep003_globulo_branco_cacador` | **limpo, 0 avisos** — Loop de 4 Passos em ordem nos 2 ciclos, H3 só em `o_que_esta_em_jogo`/`drible`, participação H3 22,7% |
| Cenas 3D (tema novo) | `--teste` inspecionado (C–H) + quadro do final | glóbulo orgânico com rim pulsante e bactéria PBR legíveis sob `microscopio`; ângulos/movimentos variados; um ajuste de enquadramento no shot D |
| Montagem/QC | `montar_final.py` + `qc_final.py` | **QC OK** — 41,9 s, 1.257 quadros exatos, 56,34 MB, SHA256 `7A103142…3511D`, −20,9 dB/−4,3 dB |
| Fontes | `fontes.py validar --checar-urls` | OK — 3 fontes, 5 afirmações, **0 erros, 0 avisos**, URLs HTTP 200 |
| Episódios anteriores | hashes | ep001 aprovado e ep002 intocados (nenhuma escrita neles neste passo) |

### Decisões, problemas e pendências

- O glóbulo é uma esfera orgânica pulsante (deslocamento), não um modelo articulado com pseudópodes em 3D — os
  pseudópodes de verdade estão no clipe H3 do drible. Um tipo de cena `fagocitose` (célula deformando para abraçar
  o alvo) seria o próximo módulo se o tema voltar.
- A bactéria é uma esfera PBR verde (sem formato de bastão no motor) — legível pelo contexto/cor, mas um
  `capsule`/`lathe` de bastão é melhoria futura barata.
- Duração-alvo de teste (42 s) mantida de propósito; nada aqui impede escalar o mesmo esqueleto para 7–10 min.
