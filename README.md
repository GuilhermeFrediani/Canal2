# Canal 2 — vídeos didáticos (3D cartoon + MiniMax H3 + narração)

Projeto isolado a partir do piloto `teste-canal2/` (que ficava dentro de `PROJETO_MINIMAX_H3_RECUPERADO`).
Aqui ficam **apenas** scripts, cenas, dados e saídas do canal. O WanGP/Pinokio e os modelos MiniMax H3
continuam compartilhados no local original e **não são modificados** por este projeto.

Os vídeos, áudios e imagens de referência usam Git LFS. Instale o Git LFS antes de clonar para baixar esses arquivos.

- Piloto atual: [`episodios/ep001_por_que_a_lua_nao_cai/final.mp4`](episodios/ep001_por_que_a_lua_nao_cai/final.mp4) — 1280×720, 30 fps, 20,03 s (aprovado; **não foi alterado** nos Passos 1 e 2).
- Registro vivo do projeto (o que é, o que foi feito em cada passo, como e resultados): [`REGISTRO_DO_PROJETO.md`](REGISTRO_DO_PROJETO.md).
- Guia editorial e de produção (estrutura de 7–10 min, fontes, checklist, orçamento de H3, modelos JSON): [`docs/GUIA_EDITORIAL.md`](docs/GUIA_EDITORIAL.md).
- Benchmarks do render 3D (GPU x SwiftShader, pipe direto): [`docs/benchmarks/RESULTADOS.md`](docs/benchmarks/RESULTADOS.md).

**Estado após o Passo 2 (29/12/2026):** render 3D em **GPU real** (AMD RX 9060 XT via ANGLE/D3D11) com
**PNG em memória → stdin do ffmpeg** (~19–23 fps contra ~3,7 fps no SwiftShader; o ep001 completo renderiza em
**22,2 s** em vez de 117 s, ou 165 s no piloto com PNGs em disco → ganho de 5,3× a 7,6×); **motor 3D parametrizável**
por cena no `roteiro.json` (o piloto continua reproduzindo bit a bit em SwiftShader); **timeline guiada pela duração
da narração**; **fluxo de fontes confiáveis** (`fontes.py` + `fontes.json` por episódio); guia editorial e modelos.

## Estrutura

```
Canal2/
├── README.md
├── REGISTRO_DO_PROJETO.md            # registro cumulativo por passo
├── MANIFEST_SHA256_passo1.txt        # hashes do Passo 1 (não alterar)
├── MANIFEST_SHA256_passo2.txt        # hashes do Passo 2
├── config/
│   ├── canal.json                    # vídeo, áudio, motor 3D (GPU/pipe padrão), H3, episódio padrão
│   └── fontes_portais.json           # feeds de descoberta (ScienceDaily, Phys.org, EurekAlert!, FAPESP, NASA) + fontes primárias
├── pipeline/
│   ├── canal_comum.py                # utilidades (config, resolução de episódio, JSON)
│   ├── gerar_audio.py                # narração (edge-tts) + música (numpy) + recalcula timeline no modo 'narracao'
│   ├── timeline.py                   # calcula inicio/fim/duração/quadros das cenas pela duração das falas
│   ├── render_frames.py              # Playwright/Chromium: GPU (padrão) ou SwiftShader; MP4 via pipe (padrão) ou PNGs
│   ├── montar_final.py               # ffmpeg: clipes_3d/*.mp4 (sem reencode) ou frames PNG + H3 + narração + música -> final.mp4
│   ├── qc_final.py                   # conferência técnica do final.mp4 (ffprobe, volumedetect, SHA256)
│   ├── revisar_roteiro.py            # revisão anti-loop/cards/H3 do roteiro antes de renderizar
│   ├── consolidar_tempos.py          # tempos.json do episódio (funciona com ou sem clipes_h3)
│   ├── fontes.py                     # feeds / pubmed / iniciar / validar (fontes.json)
│   ├── benchmark_gpu.py              # benchmark reprodutível de backends + fidelidade vs SwiftShader
│   ├── gerar_h3.py                   # wrapper do MiniMax H3: chama gen_test.py e arquiva clipe/logs
│   └── gen_test.py                   # cópia fiel do harness original (SHA256 registrado; NÃO editar)
├── motor3d/
│   ├── index.html, cena.js           # cena Three.js cartoon parametrizável (motor por cena; padrões legados p/ A/B)
│   └── package.json / package-lock.json / node_modules (three@0.170.0)
├── assets/                           # ativos compartilhados (vazio por enquanto; ver README interno)
├── docs/
│   ├── GUIA_EDITORIAL.md             # estrutura 7–10 min, fontes, checklist, orçamento H3, fluxo de produção
│   ├── exemplos/                     # roteiro_episodio_narracao.json e fontes.json (modelos válidos)
│   └── benchmarks/                   # RESULTADOS.md, JSONs medidos e PNGs comparativos
└── episodios/
    └── ep001_por_que_a_lua_nao_cai/
        ├── roteiro.json              # fonte da verdade: cenas, textos, números, tempos, narração
        ├── fontes.json               # afirmações → fontes (NASA Science, NASA NSSDC); A4 marcada 'a_revisar'
        ├── validacao_fontes.json     # saída de fontes.py validar --checar-urls
        ├── gerar_roteiro.py          # gera o roteiro.json do piloto
        ├── audio/                    # narracao_n1..n3.mp3 + musica.wav
        ├── frames/                   # 420 PNGs 3D de referência + amostras (preservados)
        ├── clipes_h3/                # h3_settings.json, h3_lua_orbita.mp4, logs e telemetria
        ├── tempos*.json              # tempos medidos de cada etapa
        ├── final.mp4, qc_final.json  # piloto aprovado (intocado)
        ├── README_passo0.md, MANIFEST_SHA256_passo0.txt
```

## Render 3D: GPU + pipe (novo padrão)

`render_frames.py` usa por padrão `--modo video --backend gpu --angle d3d11` (config `config/canal.json`):
cada quadro é renderizado no WebGL da GPU, capturado em PNG na memória via CDP
(`Page.captureScreenshot`, `optimizeForSpeed=true`) e enviado ao `stdin` do ffmpeg, que grava
`episodios/<ep>/clipes_3d/3d_<shot>.mp4` (libx264, preset medium, CRF 16, yuv420p, 30 fps). Nenhum PNG vai para o disco.
`montar_final.py` consome esses MP4s sem recodificar (valida 1280×720, h264, yuv420p e nº exato de quadros);
se `clipes_3d/` não existir, cai para `frames/3d_<shot>_%04d.png`.

| Modo | Comando | Quando usar |
|---|---|---|
| GPU + pipe (padrão) | `& $wpy pipeline\render_frames.py --episodio <ep>` | produção normal |
| SwiftShader + pipe | `& $wpy pipeline\render_frames.py --episodio <ep> --backend swiftshader` | referência de fidelidade; reproduz o ep001 aprovado **byte a byte** |
| GPU alternativa | `... --backend gpu --angle gl` ou `--angle vulkan` | testes (GL 22,7 fps, Vulkan 22,6 fps, D3D11 19,2 fps) |
| PNGs em disco (legado) | `... --modo frames --saida-frames <pasta>` | depuração / reprodução do formato do piloto |
| Inspeção rápida | `& $wpy pipeline\render_frames.py --episodio <ep> --teste [--saida-teste <pasta>]` | 2 PNGs por cena 3D (não grava sequência) |

Números medidos (detalhes e como reproduzir em [`docs/benchmarks/RESULTADOS.md`](docs/benchmarks/RESULTADOS.md)):

| Medida (ep001, shot A) | SwiftShader | GPU D3D11 (padrão) | GPU GL | GPU Vulkan |
|---|---:|---:|---:|---:|
| ms por quadro (captura CDP rápida) | 267,16 | 52,03 | 44,02 | 44,31 |
| fps no shot A (45 quadros) | 3,74 | 19,22 | 22,72 | 22,57 |

- Ep001 completo em pipe: **GPU 22,23 s** (A 10,83 s / 19,38 fps; B 10,25 s / 20,50 fps) + montagem 1,29 s = final
  `EF6BA067…38B1B`, 34,05 MB, **QC OK**; **SwiftShader 116,97 s** + montagem 1,26 s = final `243A2E9A…783EC`,
  **idêntico ao aprovado**. Áudio AAC idêntico ao aprovado nos dois.
- Determinismo na GPU: shot A repetido gerou MP4 byte a byte igual (`774C3A73…F7C3C`).
- Fidelidade GPU x SwiftShader: diferença média 3,05/255, 98 px (0,011%) acima de 60/255 no quadro amostrado
  (bordas finas/antialiasing); lado a lado, visualmente indistinguíveis. O modo SwiftShader continua sendo a
  referência para reprodução exata do piloto; na GPU o `final.mp4` não é bit a bit igual ao aprovado.

## Motor 3D parametrizável

Cada cena 3D do `roteiro.json` pode trazer `"motor": {"tipo": ..., "universo": {...}, "overlay": {...}, "anotacoes": [...]}`
corpo central/satélite (textura `terra`/`lua`/cor, escala, rotação, inclinação, contorno), órbita (R, centro, plano `e2`,
`theta_inicio`, `theta_vel`, cor, opacidade), câmera (dolly `pos_ini/pos_fim`, `look_ini/look_fim`), setas de velocidade e
gravidade (visível, comprimento, espessura, cor HDR, pulso), rastro e anotações; `overlay.modo` = `legenda` | `banner` |
`limpo` | automático. Textos (`titulo`, `titulo_html`, `chamada`, `textos`), `numeros_animados[]` e tempos de overlay
ficam fora de `motor`. Shots `"A"`/`"B"` **sem** `motor` usam os valores legados do ep001. Em episódios novos, use shots
`"C"`, `"D"`, `"E"`... Detalhes e tabela de campos: [`docs/GUIA_EDITORIAL.md`](docs/GUIA_EDITORIAL.md) seção 6.

**Tipos de cena (anti-loop, Passo 4):** `motor.tipo` declara o cenário — `"orbita"` (padrão), `"superficie"`
(chão lunar, até 3 astronautas, bandeira, módulo pousado, planeta no céu) ou `"descida"` (módulo pousando com
chama e poeira). Momento narrado como evento/lugar/pessoa vira imagem própria (H3 e/ou tipo novo), nunca a mesma
órbita repetida. Rode `py pipeline\revisar_roteiro.py --episodio <ep>` antes de renderizar: ele acusa 3+ cenas
seguidas do mesmo tipo, cena longa parada, cards demais/sobrepostos e H3 abaixo de 8%.

**Padrão visual (Passo 5):** planos curtos de 3–6 s com ângulos variados (`motor.angulo`: `aberto` | `close` |
`rasante` | `primeira_pessoa`), no máximo 1 card por vez (some com fade+scale ao fim da janela), halo Fresnel +
atmosfera nos corpos celestes, sombras suaves, câmera orgânica, relevo procedural nas esferas e poeira estelar
ambiente — tudo ligado por padrão (`fresnel`, `atmosfera`, `particulas`, `camera_organica`, `cards_desaparecer`),
exceto nos shots legados `A`/`B` do piloto ep001, que continuam pixel-idênticos. Piloto refeito nesse padrão:
`episodios/ep001_v2_por_que_a_lua_nao_cai_refeito/final.mp4` (32,2 s, QC OK).

Validado em dois episódios sintéticos temporários (removidos depois): 4 cenas novas C/D/E (órbita, câmera, overlay e
anotações só por JSON, sem editar JS) renderizadas em GPU+pipe e montadas com QC OK; um clipe H3 como primeira cena também
funcionou. A regressão do piloto (SwiftShader `--modo frames` com o `cena.js` novo) deu **420/420 quadros com pixels
idênticos** aos de referência.

## Timeline guiada pela narração

Quando `roteiro.json` tem `"timeline": {"modo": "narracao", ...}`, o `gerar_audio.py` chama `pipeline/timeline.py`
automaticamente após medir as falas: cenas 3D ganham duração = última fala + `pos_roll_s` (mínimo `duracao_min_3d_s`),
arredondada para cima em quadros; cenas H3 usam `duracao_s` (ou o clipe medido por ffprobe); falas que não couberem
geram erro claro. O script regrava `roteiro.json` e cria `timeline.json`. O piloto ep001 não tem bloco `timeline` — continua manual.

```powershell
py pipeline\timeline.py --episodio <ep> [--forcar] [--sem-gravar]     # CLI avulsa
py pipeline\gerar_audio.py --episodio <ep> [--sem-tts] [--recalcular-timeline]
```

Tempos de overlay (cards, anotações, banner) continuam em segundos dentro da cena e devem ser conferidos com `--teste`
quando o TTS mudar a duração. Modelo de roteiro: [`docs/exemplos/roteiro_episodio_narracao.json`](docs/exemplos/roteiro_episodio_narracao.json).

## Fontes confiáveis

`pipeline/fontes.py` + `config/fontes_portais.json`: feeds de descoberta (ScienceDaily, Phys.org, Agência FAPESP, NASA;
EurekAlert! desativado — RSS deu HTTP 404 em 29/12/2026), busca no PubMed (E-utilities; cai para `curl.exe` se o TLS do
Python falhar) e validação do `fontes.json` do episódio. O feed é pista: cada afirmação/número do vídeo precisa ser
conferido na fonte primária/oficial e registrado em `episodios/<ep>/fontes.json` com status (`verificado` | `a_revisar` |
`descartado`).

```powershell
py pipeline\fontes.py feeds --limite 6 [--portal nasa --portal physorg --busca lua --resumo]
py pipeline\fontes.py pubmed --termo "moon orbit tidal locking" --limite 5
py pipeline\fontes.py iniciar --episodio <ep> --titulo "<título>"
py pipeline\fontes.py validar --episodio <ep> --checar-urls
```

No ep001, `fontes.json` registra A1–A3 `verificado` (NASA Science "Moon Facts" e NASA NSSDC "Moon Fact Sheet") e A4
(`a_revisar`): o card "1,5 mm/s" do piloto mistura distância no 1º segundo com velocidade; o valor derivado é
a = v²/R = 2,72 mm/s², queda de ½·a·t² = **1,36 mm** (≈1,4 mm) no 1º segundo. O piloto **não foi alterado**;
a lição está no guia editorial (seção 3). `validar --checar-urls` no ep001: OK, 0 erros, 1 aviso (A4), URLs HTTP 200.

## Produção de um episódio novo (resumo)

```powershell
cd "$env:USERPROFILE\Desktop\Canal2"
$wpy = 'C:\pinokio\api\wan2gp-amd\app\env\Scripts\python.exe'
$ep  = 'ep002_<tema>'

# 0) fontes e roteiro (modelo em docs\exemplos\)
py pipeline\fontes.py iniciar --episodio $ep --titulo "<título>"
py pipeline\fontes.py feeds --limite 8
#    escreva episodios\$ep\roteiro.json (timeline.modo = "narracao") e preencha fontes.json

# 1) clipes H3 novos (~4,4 min por clipe; pular se reaproveitar/ não houver)
py pipeline\gerar_h3.py --episodio $ep --settings clipes_h3\h3_settings.json --tag CANAL2_H3 --nome-saida h3_gancho.mp4

# 2) áudio + timeline automática
py pipeline\gerar_audio.py --episodio $ep

# 3) inspeção visual e render 3D (GPU + pipe por padrão -> clipes_3d\3d_<shot>.mp4)
& $wpy pipeline\render_frames.py --episodio $ep --teste
& $wpy pipeline\render_frames.py --episodio $ep

# 4) montagem, QC, tempos e fontes
py pipeline\montar_final.py --episodio $ep
py pipeline\qc_final.py --episodio $ep
py pipeline\consolidar_tempos.py --episodio $ep
py pipeline\fontes.py validar --episodio $ep --checar-urls
```

Fluxo completo, regras editoriais (gancho nos primeiros 5 s com o melhor H3, 5 blocos, 1–2 H3 na virada, orçamento de
H3, checklist de arredondamento/unidades) e notas de operação: [`docs/GUIA_EDITORIAL.md`](docs/GUIA_EDITORIAL.md).

## Como reproduzir o ep001 (referência; não sobrescreve o aprovado)

Requisitos: `py` do sistema com `edge-tts`, `numpy`, `pillow`; Python do WanGP (Playwright) em
`C:\pinokio\api\wan2gp-amd\app\env\Scripts\python.exe`; `ffmpeg`/`ffprobe` no PATH; internet para o TTS.

```powershell
cd "$env:USERPROFILE\Desktop\Canal2"
$wpy = 'C:\pinokio\api\wan2gp-amd\app\env\Scripts\python.exe'
$tmp = "$env:TEMP\canal2_teste"

# 1) roteiro (preserva durações já medidas) e áudio (TTS + música) — opcional se audio\ já existe
py episodios\ep001_por_que_a_lua_nao_cai\gerar_roteiro.py
py pipeline\gerar_audio.py --episodio ep001_por_que_a_lua_nao_cai

# 2) render 3D completo em GPU+pipe -> pasta temporária (~22 s)
& $wpy pipeline\render_frames.py --episodio ep001_por_que_a_lua_nao_cai `
    --saida-video-dir "$tmp\clipes_3d" --saida-tempos "$tmp\tempos_3d.json"

# 3) montagem + QC em arquivos temporários (não toca no final.mp4 aprovado)
py pipeline\montar_final.py --episodio ep001_por_que_a_lua_nao_cai `
    --clipes-3d-dir "$tmp\clipes_3d" --saida "$tmp\final.mp4" --saida-tempos "$tmp\tempos_montagem.json"
py pipeline\qc_final.py --episodio ep001_por_que_a_lua_nao_cai --arquivo "$tmp\final.mp4" --sem-gravar

# reprodução bit a bit do aprovado: troque --backend gpu por --backend swiftshader (ou --modo frames)
# benchmark de backends:
& $wpy pipeline\benchmark_gpu.py --episodio ep001_por_que_a_lua_nao_cai --shot A --frames 45
```

Atenção: rodar `render_frames.py`/`gerar_audio.py`/`montar_final.py` **sem** os redirecionamentos grava dentro de
`episodios\ep001_por_que_a_lua_nao_cai\` (o `final.mp4` e o `roteiro.json` aprovados só devem ser sobrescritos de propósito).

## Pendências / próximos passos

1. **Ep001 completo (7–10 min)** com pesquisa, `fontes.json`, roteiro de ~1.100–1.650 palavras, 4–6 capítulos, 3–5 clipes
   H3 (incluindo o melhor no gancho), narração, legendas `.srt`, thumbnail e cartela/ficha de fontes; cronometrar para
   calibrar o custo real (estimativa: ~20–24 min de máquina, dominado pelo H3).
2. **Componentes 3D genéricos** além de "corpo central + satélite em órbita + setas + rastro + anotações/cards":
   gráfico de barras, comparação de escala, linha do tempo, contador, quiz, cartela de fontes, texturas próprias,
   mais de um satélite.
3. **Legendas `.srt`**, thumbnail e cartela de fontes no pipeline.
4. **Validar `gerar_h3.py` de ponta a ponta** no primeiro clipe novo (no piloto ele foi só wrapper; não foi reexecutado).
5. **Voz/TTS para monetização:** decidir entre voz própria ou TTS com licença comercial (hoje `edge-tts`, serviço não
   oficial da Microsoft).
6. **Fidelidade/qualidade:** decidir se a diferença de rasterização GPU x SwiftShader importa para publicação (hoje o
   GPU é o padrão de produção e o SwiftShader é a referência bit a bit); avaliar 1080p/24–30 fps em passo futuro.
7. **Limpeza opcional** de `frames/` do ep001 (366 MB, preservados como referência) e dos PNGs de `clipes_3d/` após
   aprovação de cada episódio; corrigir o card A4 do ep001 numa futura regravação.

## Ambiente (verificado em 29/12/2026)

- `C:\pinokio\api\wan2gp-amd\app\env\Scripts\python.exe` → Python 3.12.13 (Playwright 1.65.2, PIL 11.3.0, numpy 2.1.2);
- `py` → Python 3.12.10 (edge-tts 7.4.3, numpy, pillow); `ffmpeg`/`ffprobe` 9.0.2; Node v26.15.0;
- Chromium instalado pelo Playwright (o caminho pode ser configurado em `config/canal.json`);
- GPU AMD Radeon RX 9060 XT (driver 32.0.32031.5009), WebGL `ANGLE (AMD, AMD Radeon RX 9060 XT Direct3D11 vs_5_0 ps_5_0, D3D11)`;
- `wgp_config.json` de produção (Pinokio) não foi alterado por este projeto: SHA256 `0919CF48…22E806`, mtime 25/12/2026 19:23:10
  (hashes completos no registro e nos manifestos).
