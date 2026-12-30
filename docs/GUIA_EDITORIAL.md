# Guia editorial e de produção — Canal 2

Versão do Passo 2 (29/12/2026). Este guia vale para os episódios longos (7–10 min) do Canal 2. O piloto de 20 s
(`ep001_por_que_a_lua_nao_cai`) é a referência visual e técnica; o formato longo está descrito aqui.

Arquivos de apoio:
- [`exemplos/roteiro_episodio_narracao.json`](exemplos/roteiro_episodio_narracao.json) — modelo de roteiro no modo timeline `narracao`.
- [`exemplos/fontes.json`](exemplos/fontes.json) — modelo de `fontes.json` (preenchido com fontes reais da NASA, válido para `fontes.py validar`).
- `../config/fontes_portais.json` — portais e fontes primárias usados pelo `pipeline/fontes.py`.
- `benchmarks/RESULTADOS.md` — tempos medidos do render 3D (GPU x SwiftShader).

---

## 1. Estrutura do episódio (7–10 min)

Cinco blocos, sempre na mesma ordem. As porcentagens valem tanto para 7 quanto para 10 min.

| Bloco | 10 min | 7 min | % | Objetivo | O que entra | H3 |
|---|---|---|---|---|---|---:|
| 1. **Gancho** | 0:00–0:30 | 0:00–0:21 | 5% | prender em 5 s | **o clipe H3 mais impressionante do episódio começa em 0:00** (nos primeiros 5 s) + 1 cena 3D com a pergunta central | 1 |
| 2. **Contexto** | 0:30–2:00 | 0:21–1:24 | 15% | por que importa | 1–2 cenas 3D; 1–2 números verificados; onde isso aparece no mundo real | 0 |
| 3. **Mecanismo / dados** | 2:00–6:00 | 1:24–4:12 | 40% | explicar passo a passo | 3–5 cenas 3D (o coração do vídeo); cada número novo com fonte em `fontes.json` | 0 (excepcionalmente 1 clipe curto de "uau") |
| 4. **Virada** | 6:00–8:00 | 4:12–5:36 | 20% | surpreender e reinterpretar | **1–2 clipes H3** no ponto de surpresa + 3D explicando a virada | 1–2 |
| 5. **Conclusão + gancho de comentários** | 8:00–10:00 | 5:36–7:00 | 20% | fixar e engajar | 3D com resumo em 3 frases + pergunta para os comentários; sem cartela longa | 0 |

Regras do gancho:
- **Primeiros 5 segundos = melhor imagem do vídeo.** Use o clipe H3 mais forte como primeira cena (`tipo: "h3"`, `duracao_s` 5–6 s).
  A narração do gancho começa junto (offset padrão 0,15 s no H3).
- **Sem introdução longa:** nada de vinheta, logo animado, "olá, seja bem-vindo". A tarja e o título entram em menos de 1 s.
- O gancho precisa funcionar **sem áudio** (muita gente assiste no mudo): a imagem H3 tem de ser autoexplicativa.
- A pergunta central aparece no gancho e só é respondida na virada/conclusão.

Regras de variação (cada vídeo é diferente do anterior):
- Não repita a mesma abertura, a mesma metáfora, a mesma paleta ou a mesma ordem interna de cenas. Varie o gancho (clipe H3 novo),
  as cores/texturas do motor 3D, a câmera e o tipo de explicação (analogia, contraste, escala, "e se...").
- O motor 3D tem um visual cartoon "acabado": toon de 4 faixas, contorno, bloom, vinheta, granulado e câmera em movimento.
  Toda cena 3D nova deve ser conferida com `render_frames.py --teste` antes do render completo.
- **Meça o tempo total** de cada etapa (os scripts já gravam `tempos_*.json`). Número de cenas e de clipes H3 é decisão de orçamento.

**Anti-loop visual (obrigatório — lição do ep002):** o erro mais comum é a mesma órbita 3D repetida por minutos
enquanto a narração muda de assunto. Regras:
- **Nunca 3 cenas 3D seguidas do mesmo `motor.tipo`.** Declare o tipo explicitamente em toda cena
  (`orbita` | `superficie` | `descida` — ver seção 6); tipo ausente é assumido `orbita` e conta como repetição.
- **Cada momento narrado como evento, lugar ou pessoa vira imagem própria:** ex. "a Apollo desceu à Lua" →
  clipe H3 da descida +, em seguida, cena 3D `superficie` com os astronautas (não a órbita Terra–Lua de fundo).
  A órbita é um recurso de *mecanismo* (gravidade, trajetória), não um papel de parede universal.
- **Cena 3D longa (>45 s) precisa de eventos visuais** (cards/anotações ao longo da cena) ou deve ser dividida/
  trocada de tipo no meio. Na dúvida, encurte a cena.
- **Cards com parcimônia:** no máximo **2 por cena**, **nunca sobrepostos**, visível por **≤8 s** cada. Se um número
  não é o ponto da fala daquele instante, ele não vira card — fica na narração/legenda.
- Antes de renderizar, rode `py pipeline/revisar_roteiro.py --episodio <ep>` e corrija os avisos (ele aponta loop,
  cards demais/sobrepostos, cena longa parada e H3 de menos). O piloto ep001 é legado e não segue estas regras.

### Padrão de montagem, visual e narrativa (Passo 5 — permanente)

- **Cortes rápidos:** nenhum plano contínuo acima de **3–4 s** como alvo (planos de narração contínua até ~6 s são o
  teto prático; o validador acusa >8 s e reprova >20 s). Oscile entre H3 e 3D: evento épico/humano na fala →
  corte H3 de **2–4 s** → **corte imediato para um novo ângulo 3D** (nunca volte ao mesmo enquadramento).
- **Ângulos 3D (`motor.angulo`):** alterne `aberto` (wide orbital), `close` (detalhe/corpo central),
  `rasante` (baixo, perto do plano da órbita/superfície) e `primeira_pessoa` (só `orbita`: câmera colada no
  satélite olhando para o corpo central). Três cenas seguidas com o mesmo ângulo = loop (o validador acusa).
- **Interface limpa:** no máximo **1 dado/métrica em destaque por vez** (e, por padrão, 1 card por cena). O card
  entra quando a narração fala do número e **desaparece em seguida** com fade+scale (`cards_desaparecer`, padrão);
  card fora do intervalo da fala correspondente é apontado pelo validador.
- **Padrão gráfico do motor (ligado por padrão):** halo Fresnel + atmosfera translúcida nos corpos celestes,
  sombras suaves (`PCFSoftShadowMap`), câmera orgânica com micro-oscilação amortecida determinística,
  `normalMap`/`roughnessMap` procedurais nas esferas planetárias e partículas de poeira estelar em deriva.
  Campos: `fresnel`, `atmosfera`, `particulas`, `camera_organica` (ver seção 6). Exceção de legado: shots `A`/`B`
  sem `motor` (piloto ep001) desligam tudo isso para continuar reproduzíveis pixel a pixel.
- **Storytelling:** hook de quebra de padrão nos **0–3 s** (afirmação chocante/pergunta provocativa, sem contexto
  lento); **open loops** — cada resposta científica abre uma consequência/pergunta para o bloco seguinte;
  linguagem simples e direta, ancorada na ação visual ("o módulo desce…", "ele erra o alvo…"), não em abstração.

### Loop de 4 Passos (obrigatório — Passo 6)

**Proibido** abrir com conceito enciclopédico ou explicação calma. Cada bloco narrativo é um ciclo de 4 passos
(não um ciclo único por vídeo — o ciclo se repete a cada bloco):

1. **`o_que_esta_em_jogo` (0–3 s do bloco):** quem está em risco (o corpo, a célula, o planeta, os cientistas),
   o que pode ser perdido/destruído e a urgência/prazo. **Corte H3 aqui** quando o momento for épico/humano.
2. **`grande_pergunta`:** só o contexto mínimo para o espectador *precisar* da resposta científica.
3. **`drible` (subversão A→B):** o senso comum espera A; o fato científico entrega B. **Corte H3 aqui também.**
   Preencha `expectativa_A` e `subversao_B` na cena.
4. **`novo_gancho` (open loop):** antes de fechar o bloco, dispare a pergunta/complicação que puxa a próxima cena.

Schema por nó de cena no `roteiro.json`:

```json
{"passo_storytelling": "o_que_esta_em_jogo | grande_pergunta | drible | novo_gancho",
 "expectativa_A": "...", "subversao_B": "...", "tempo_max_cena_segundos": 4}
```

O `revisar_roteiro.py` confere a sequência cíclica, A/B preenchidos no `drible`, H3 só em
`o_que_esta_em_jogo`/`drible` e o `tempo_max_cena_segundos` de cada cena. Técnicas de motor por tema/cena
(PBR, SSS, deslocamento, presets de luz/câmera, DOF, partículas…): ver [`TECNICAS_3D.md`](TECNICAS_3D.md).

Tamanho do roteiro: a fala medida do TTS ficou em **~2,9–3,6 palavras/s** (voz `pt-BR-FranciscaNeural`, taxa +12% a +22%).
Com ~90% do vídeo com narração, **7–10 min ≈ 1.100–1.650 palavras faladas**. O restante do tempo são pausas, banner final e
respiros das cenas.

---

## 2. Pesquisa e fontes

Fluxo: **descobrir a pauta → ler a fonte primária → registrar em `fontes.json` → só então escrever o número no roteiro.**

### 2.1 Portais de descoberta (`config/fontes_portais.json`)

| Portal | Uso | Situação em 29/12/2026 |
|---|---|---|
| ScienceDaily (`sciencedaily`) | descoberta de estudos recentes | RSS OK (o XML tem um comentário inválido após `</rss>`; o leitor já corta) |
| Phys.org (`physorg`) | descoberta em física/tecnologia | RSS OK |
| NASA (`nasa`) | notícias oficiais e dados espaciais | RSS OK |
| Agência FAPESP (`fapesp`) | pesquisa brasileira | feed válido, mas retornou 0 itens no teste; conferir de novo |
| EurekAlert! (`eurekalert`) | descoberta | **RSS indisponível (HTTP 404)** em 29/12/2026; usar a busca manual em https://www.eurekalert.org/news-releases/browse |

Fontes primárias: **PubMed / NCBI E-utilities** (biologia, saúde, astronomia biológica etc.), **Our World in Data**
(dados consolidados; confira sempre a fonte original citada na página) e **DOI.org** para abrir o artigo.

```powershell
cd <RAIZ_DO_PROJETO>
py pipeline\fontes.py feeds --limite 6                       # todos os portais ativos
py pipeline\fontes.py feeds --portal nasa --portal physorg --busca lua --limite 5 --resumo
py pipeline\fontes.py pubmed --termo "moon orbit tidal locking" --limite 5
py pipeline\fontes.py iniciar --episodio ep002_<tema> --titulo "<título>"    # cria fontes.json modelo
py pipeline\fontes.py validar --episodio ep002_<tema> --checar-urls          # valida + grava validacao_fontes.json
```

O feed é **pista**, não prova. A afirmação do roteiro precisa ser conferida na fonte primária/oficial (artigo, agência,
órgão oficial, artigo indexado) e registrada em `episodios/<nome>/fontes.json` com URL, data de acesso e status.

### 2.2 `fontes.json`

- `fontes[]`: `id` (F1, F2...), `titulo`, `autores`, `ano`, `veiculo`, `tipo` (`portal` | `artigo_primario` | `dados_oficiais` | `institucional` | `livro`), `url`, `doi`, `acessado_em` (AAAA-MM-DD), `notas`.
- `afirmacoes[]`: `id` (A1, A2...), `afirmacao`, `valor`, `unidade`, `cena_id`, `falas` (ids da narração), `fontes` (ids),
  `status` (`verificado` | `a_revisar` | `descartado`), `observacao`.
- Regra: **toda afirmação/numero que aparece no vídeo (narração, card, rodapé, legenda) tem uma linha em `afirmacoes`**, mesmo quando derivada.
- `fontes.py validar` acusa erros (campo obrigatório, id repetido, fonte inexistente) e avisos (status não verificado,
  valor numérico sem unidade). Com `--checar-urls` testa o HTTP de cada fonte. O resultado fica em `validacao_fontes.json`.

---

## 3. Checklist de checagem e arredondamento

Faça **duas leituras** do roteiro antes de gerar o áudio:

1. **Leitura de conteúdo** (contra as fontes): cada número e afirmação causal está em `fontes.json` com status
   `verificado` ou com a observação explicando o cálculo? Alguma afirmação forte ficou sem fonte?
2. **Leitura de consistência** (card × narração × legenda × rodapé): os mesmos valores, unidades e arredondamentos aparecem
   em todos os lugares? O que a narração diz bate com o que o card mostra e com o que o banner final repete?

Checklist de unidades e arredondamento:
- [ ] Arredonde **uma única vez**, no fim do cálculo; não "arredonde duas vezes" (ex.: 3.679,2 km/h → 3.680 km/h no card e
      "três mil seiscentos e oitenta" na fala).
- [ ] Unidade correta: distância (mm, km), velocidade (mm/s, km/h), aceleração (mm/s²), período (dias). **Não misture**
      "quanto caiu no primeiro segundo" (mm) com "velocidade após 1 s" (mm/s).
- [ ] Quando o valor for derivado, diga isso na observação e considere "cerca de / quase / aproximadamente" na fala.
- [ ] Compare ordens de grandeza (ex.: 1,4 mm ≈ espessura de um grão de areia) — analogia só se for verdadeira.
- [ ] Distinga valores parecidos: período sideral (27,3217 dias) × período sinódico (29,53 dias); distância média × perigeu/apogeu.
- [ ] Se o roteiro mudar um número, procure o mesmo número em todo o `roteiro.json` e no `fontes.json`.

**Exemplo real (piloto ep001, manter como lição):** o card dizia "queda em direção à Terra: 1,5 mm/s" e a fala "cai quase
um milímetro e meio por segundo". Com v = 1,022 km/s e R = 384.400 km, a aceleração é v²/R = 2,72 mm/s²; no primeiro
segundo a Lua "cai" ½·a·t² = **1,36 mm** (arredonda para 1,4 mm) e a velocidade em direção à Terra após 1 s é
**2,72 mm/s**. O "1,5 mm" é aproximação didática; o card "1,5 mm/s" mistura distância por segundo com velocidade. Isso ficou
registrado como `A4` com status `a_revisar` em `episodios/ep001_por_que_a_lua_nao_cai/fontes.json`; o piloto aprovado
**não foi alterado**. Em futuras gravações, o correto seria "cai cerca de 1,4 mm no primeiro segundo" (sem "/s").

---

## 4. Orçamento de H3 (clipes "uau")

Medido no piloto: **1 clipe de 6,683 s** (158 quadros a 24 fps, 864×480, 4 passos, GGUF Q4_K_M) custou **265,1 s de parede**
(~4,4 min), 221,3 s efetivos do submit ao MP4, pico de 3.374 MB de VRAM reservada. O áudio nativo do H3 é descartado.

- **Quantidade:** 1 clipe a cada 2–3 min de vídeo → **3–5 clipes** num episódio de 7–10 min (3–4 em 7 min; 4–5 em 10 min).
  Isso custa **~13–22 min de máquina** só de H3 — é o item mais caro do orçamento.
- **Onde usar:** obrigatoriamente no **gancho** (o melhor clipe, começando em 0:00, aparecendo nos primeiros 5 s) e **1–2 na virada**.
  Fora esses dois pontos, use H3 nos **picos visuais da narrativa** — momentos que são um evento, um lugar ou uma
  pessoa (uma descida à Lua, uma colisão, uma erupção, um animal em ação): a fala descreve o que está acontecendo
  na tela, e a cena 3D seguinte explica o mecanismo. Não use H3 no meio de uma explicação com números: o H3 não é
  confiável para texto legível nem para número exato — isso é papel do overlay 3D. Referência de participação:
  **≥8% da duração** em H3 (o validador `revisar_roteiro.py` avisa abaixo disso).
- **Prompt do H3:** cena visual de impacto, sem placas/textos, sem mãos segurando objetos com escrita; o "o quê" científico
  é explicado pela narração e pelo 3D em volta.
- **Custo dos outros itens (estimativa medida no ep001 / projetada):** render 3D em GPU ≈ 19–20 fps → **1 min de 3D ≈ 91 s**;
  um episódio de 8 min com 70% em 3D (~336 s de cenas, ~10.080 quadros) ≈ **8,5 min** de render 3D (contra ~45 min em SwiftShader);
  áudio (TTS + música) ≈ 1–2 min; montagem ≈ 10–30 s. **Total estimado de um episódio de 8 min: ~20–24 min de máquina**, dominado pelo H3.
- **Controle:** grave `tempos_h3`/logs no `clipes_h3/` e some tudo em `tempos.json` (`consolidar_tempos.py`). Não reexecute H3 sem necessidade.

---

## 5. Roteiro (`roteiro.json`) no modo timeline `narracao`

O `roteiro.json` é a fonte da verdade do episódio. Caminhos (`audio/...`, `clipes_h3/...`) são relativos à pasta do episódio.
Modelo completo em [`exemplos/roteiro_episodio_narracao.json`](exemplos/roteiro_episodio_narracao.json).

```json
"timeline": {"modo": "narracao", "pre_roll_s": 0.25, "pos_roll_s": 0.8, "pausa_entre_falas_s": 0.35, "duracao_min_3d_s": 4.0},
"cenas": [
  {"id": "gancho_h3", "tipo": "h3", "arquivo": "clipes_h3/h3_gancho.mp4", "duracao_s": 6.0},
  {"id": "gancho_3d", "tipo": "3d", "shot": "C", "titulo_html": "...", "textos": {...}, "motor": {...}, "numeros_animados": [...]},
  {"id": "contexto_3d", "tipo": "3d", "shot": "D", "duracao_fixa_s": 12.0, "motor": {...}}
],
"narracao": [
  {"id": "g1", "cena_id": "gancho_h3", "texto": "...", "arquivo": "audio/g1.mp3"},
  {"id": "g2", "cena_id": "gancho_3d", "texto": "...", "arquivo": "audio/g2.mp3"}
],
"musica": {"arquivo": "audio/musica.wav", "volume": 0.16, "duracao_s": 0}
```

Como o `pipeline/timeline.py` calcula (chamado automaticamente por `gerar_audio.py` quando `timeline.modo == "narracao"`):
- **Cena 3D:** `duracao = max(duracao_min_s, fim_da_última_fala + pos_roll_s)`, arredondada **para cima** em quadros
  (`frames = ceil(duracao × fps)`); a duração final é `frames / fps`. Com `duracao_fixa_s`, vale a fixa (e as falas precisam caber).
- **Cena H3:** duração fixa (`duracao_s`; se ausente, medida com `ffprobe` no clipe). `frames` do segmento = `round(duracao_s × 30)`.
- **Falas:** a primeira de cada cena começa em `pre_roll_s` (0,25 s) nas cenas 3D ou `offset_h3_s` (0,15 s) nas H3; as
  seguintes começam em `fim_da_anterior + pausa_entre_falas_s` (0,35 s). `offset_s` e `pausa_antes_s` no item sobrescrevem.
- Se a fala não couber na cena H3 ou numa cena 3D com `duracao_fixa_s` (tolerância 0,02 s), o script **falha com erro claro**.
- Saída: `roteiro.json` atualizado (`inicio_s`, `fim_s`, `duracao_s`, `frames`, `inicio_s` das falas, `duracao_final_s`,
  `musica.duracao_s`) + `timeline.json` com o resumo.
- O modo `manual` (ou a ausência de `timeline`) não recalcula nada — é o caso do piloto ep001.
- **Atenção:** os tempos de overlay (cards `t_inicio`/`t_fim`, anotações `t_in`, `banner_t_inicio`, `legenda_janela`) são
  em segundos **dentro da cena** e continuam manuais. Se o TTS mudar a duração da cena, revise esses tempos e confira com `--teste`.
- Versão longa: para o alvo de 7–10 min, some as durações das falas (~3 palavras/s). Ajuste `pos_roll_s` (respiro no fim da cena)
  e `pausa_entre_falas_s` conforme o ritmo.

---

## 6. Motor 3D: bloco `motor` por cena

Cada cena 3D pode trazer `"motor": {universo, overlay, anotacoes}`. O que não for informado usa o padrão genérico
(`BASE_GENERICO` do `motor3d/cena.js`). **Shots chamados `"A"` ou `"B"` sem bloco `motor` usam os valores legados do piloto ep001** —
em episódios novos, comece os shots em `"C"`, `"D"`, `"E"`... e nomeie livremente.

| Campo | Significado | Padrão genérico |
|---|---|---|
| `universo.corpo_central` | `textura` (`terra` \| `lua` \| `cor`), `cor` (CSS, quando `textura: "cor"`), `escala`, `rot_base`, `rot_vel`, `inclinacao` (rad), `contorno_cor` | terra, 1,35, 0,6, 0,11, 0,15 |
| `universo.satelite` | idem, para o corpo que orbita | lua, 0,44, −0,4, 0,2 |
| `universo.orbita` | `R` (raio), `centro` [x,y,z], `e2` (direção do 2º eixo; a órbita é a elipse no plano de e1=(1,0,0) e e2), `theta_inicio`, `theta_vel` (rad/s), `cor` (número 0xRRGGBB ou CSS), `opacidade` | R 3,0, centro [−1,35,−0,35,0], theta 0,5, vel −0,62, azul |
| `universo.camera` | `pos_ini`/`pos_fim` [x,y,z] e `look_ini`/`look_fim` [x,y,z]; interpolação suave ao longo da cena (dolly) | — |
| `universo.setas.velocidade` / `.gravidade` | `visivel`, `comp` (comprimento), `esp` (espessura), `cor` [r,g,b] em HDR linear (valores > 1 brilham no bloom) | ambas visíveis |
| `universo.setas.pulso_amp`, `pulso_freq` | pulsação da seta de gravidade | 0,14 / 5,2 |
| `universo.rastro` | `n` (pontos), `dt` (s), `cor` [r,g,b] HDR, `opacidade` | 42 / 0,07 |
| `overlay.modo` | `"legenda"` (pill na base com `chamada`), `"banner"` (frase final grande com `textos.final`/`final_html`), `"limpo"`; `null` = automático (banner se houver `final`/`final_html`; legenda se houver `chamada`/`textos.legenda`) | automático |
| `overlay.legenda_janela` | `[t_entra, t_sai|null, fade]` em s de cena (`null` = até `dur − 0,45`) | [1,65, null, 0,35] |
| `overlay.banner_t_inicio` | instante em s de cena em que o banner entra (ou `textos.banner_t_inicio`) | 4,15 |
| `anotacoes[]` | `classe` (`vel` ciano \| `grav` laranja), `texto`, `direcao` (`velocidade` \| `gravidade`), `extra` (deslocamento ao longo da seta), `extra_vel`/`extra_grav`, `dy` (px), `t_in`, `fade_in`, `t_out`, `fade_out`, `cor` | nenhuma |
| `tipo` | cenário da cena: `"orbita"` (corpo central + satélite, padrão), `"superficie"` (superfície lunar com astronautas/bandeira/módulo), `"descida"` (módulo pousando). **Declare explicitamente em toda cena nova** — ver regra anti-loop na seção 1 | `"orbita"` |
| `superficie.*` (só tipo `superficie`) | `chao_pos`/`chao_escala` (chão), `ceu:{pos,escala}` (planeta no céu), `astronautas[]:{pos,escala,aceno,rot_y}` (até 3; o 1º é a âncora das anotações), `bandeira:{pos}`, `modulo:{pos,escala,visivel,rot_y}`, `camera` (como `universo.camera`) | ver `BASE_GENERICO.superficie` no `cena.js` |
| `descida.*` (só tipo `descida`) | `modulo_ini`/`modulo_fim` [x,y,z], `t_pouso` (s de cena; padrão 55% da cena), `escala`, `ceu_visivel`+`ceu:{pos,escala}`, `camera`. Chama acesa até o pouso; poeira irradia depois | ver `BASE_GENERICO.descida` |
| `angulo` | preset de câmera: `"aberto"` \| `"close"` \| `"rasante"` \| `"primeira_pessoa"` (só `orbita`; câmera no satélite olhando o centro). Mesclado antes do `motor` — `camera` explícita sempre vence | `null` (câmera genérica) |
| `preset_luz` | clima de luz da cena: `"cosmico"` (padrão) \| `"microscopio"` \| `"estudio_tech"` \| `"laboratorio"` (módulo `cenas3d/iluminacao.js`) | `"cosmico"` |
| `material` (+ `universo.<corpo>.material`) | `"toon"` (padrão) \| `"pbr"` \| `"organico_fresnel"` (SSS aproximado) — módulo `cenas3d/materiais.js` | `null` = toon |
| `deslocamento:{amplitude,frequencia,velocidade}` | ruído procedural nos vértices (pulso biológico, membranas) | `null` |
| `movimento_camera` | `"flythrough"` \| `"orbital_focus"` (push-in girando) \| `"cut_zoom"` (punch-in rápido) — módulo `cenas3d/cameras.js` | `null` (só dolly+spring) |
| `pos` | pós opcionais por cena: `dof{visivel,abertura,maxblur}`, `desfoque_movimento{visivel,damp}` | desligados |
| `particulas{...}` | estendido: `direcao:[x,y,z]`, `cor`, `tamanho`, `fluxo: deriva\|chuva\|dados` (módulo `cenas3d/particulas.js`) | deriva [1,0,0] |
| `fresnel:{visivel,intensidade,cor}` | halo de borda (rim light) aditivo nos astros; na Terra combina com `atmosfera` | ligado, 1,0, [0.35,0.75,1.6] |
| `atmosfera:{visivel,intensidade,cor,escala}` | camada translúcida brilhante ao redor do corpo central (só faz sentido com ar: Terra) | ligado, 1,5, azul, escala 1.22 |
| `particulas:{visivel,velocidade}` | poeira estelar/micrometeoritos em deriva determinística (função de `t`) | ligado, 0.35 |
| `camera_organica` | micro-oscilação amortecida (spring) sobre o dolly suave; sem estado, reproduzível | `true` |
| `cards_desaparecer` | card some com fade+scale logo após `t_fim` (antes ficava na tela até o fim da cena) | `true` |

Sombras suaves (`PCFSoftShadowMap`) e relevo (`normalMap`/`roughnessMap` procedurais) são padrão do motor e não têm
campo próprio: sombras valem para astronautas/módulo/bandeira sobre o chão (tipos `superficie`/`descida`);
o relevo vale para texturas `terra`/`lua`. Shots legados `A`/`B` sem `motor` desligam esse padrão inteiro.

Textos e números da cena (fora de `motor`):
- `titulo` / `titulo_html` (o HTML aceita `<span class="destaque">`, `.amarelo`, `.ciano`), `chamada`;
- `textos`: `tarja`, `rodape`, `final`/`final_html` (banner), `banner_t_inicio`, `legenda_numeros`;
- `numeros_animados[]`: `rotulo`, `valor`, `sufixo`, `casas`, `t_inicio`, `t_fim`, `classe` (`ciano` opcional), `cor` (borda opcional).
  O segundo card é ciano por padrão.

Enquadramento (importante — foi visto no teste sintético): os cards ocupam a direita-alta (x ≳ 940 px, y 92–350 px), o título
ocupa a esquerda-alta (x 42–800 px, y 96–250 px) e legenda/banner ficam na base (y ≈ 560–700 px). Escolha `centro`, `R`, `e2`,
`camera` e `dy` das anotações para o satélite e as setas ficarem na região central (x ≈ 300–900 px, y ≈ 230–560 px). Sempre rode
`render_frames.py --teste` e olhe os PNGs antes do render completo.

Nos tipos `superficie`/`descida`, as setas de velocidade/gravidade são ocultadas e as anotações ancoram no 1º
astronauta (superfície) ou no módulo (descida); `universo.*` só importa para `camera` nesses tipos.

Limites atuais do motor (o que ele **não** faz ainda): componentes além dos três tipos acima (ex.: gráfico de barras,
comparação de escala, linha do tempo, quiz, cartela de fontes); texturas personalizadas além de `terra`, `lua` e cor
sólida; mais de um satélite por cena; outros ambientes de superfície além da Lua (reutilizar `superficie` com
`chao`/`ceu` de outras cores é possível, mas ainda sem vegetação/água próprias). Isso é trabalho para os próximos passos.

---

## 7. Fluxo de produção de um episódio novo

```powershell
cd <RAIZ_DO_PROJETO>
$wpy = 'C:\pinokio\api\wan2gp-amd\app\env\Scripts\python.exe'   # Python do WanGP (Playwright)
$ep  = 'ep002_<tema>'

# 0) pasta, fontes e roteiro
New-Item -ItemType Directory -Force "episodios\$ep" | Out-Null
py pipeline\fontes.py iniciar --episodio $ep --titulo "<título>"
py pipeline\fontes.py feeds --limite 8                      # descobrir pautas
py pipeline\fontes.py pubmed --termo "<termo>" --limite 5   # se for o caso
#    escreva episodios\$ep\roteiro.json (modelo em docs\exemplos\roteiro_episodio_narracao.json) e preencha fontes.json

# 1) clipes H3 (só se o episódio tiver cena H3 nova; ~4,4 min por clipe, sem retry automático)
#    settings em episodios\$ep\clipes_h3\h3_settings.json (copie e ajuste o do ep001); depois:
py pipeline\gerar_h3.py --episodio $ep --settings clipes_h3\h3_settings.json --tag CANAL2_H3 --nome-saida h3_gancho.mp4

# 2) áudio (TTS + música) -> recalcula a timeline pela duração da narração
py pipeline\gerar_audio.py --episodio $ep

# 2b) revisão anti-loop/cards/H3 do roteiro (corrija os avisos antes de renderizar)
py pipeline\revisar_roteiro.py --episodio $ep

# 3) inspeção visual rápida (2 PNGs por cena 3D; não grava sequência)
& $wpy pipeline\render_frames.py --episodio $ep --teste

# 4) render 3D em GPU -> episodios\$ep\clipes_3d\3d_<shot>.mp4 (pipe direto, sem PNGs em disco)
& $wpy pipeline\render_frames.py --episodio $ep

# 5) montagem (usa clipes_3d sem reencode + H3 + narração + música) e conferência
py pipeline\montar_final.py --episodio $ep
py pipeline\qc_final.py --episodio $ep
py pipeline\fontes.py validar --episodio $ep --checar-urls
```

Notas de operação:
- `gerar_audio.py --sem-tts` só mede MP3 existentes (útil para recalcular timeline sem regerar voz); `--recalcular-timeline`
  força o recálculo mesmo fora do modo `narracao`. O TTS do edge-tts não é bit-determinístico (mesma duração aproximada, bytes
  diferentes): se regerar a voz, a timeline muda alguns centésimos e o render 3D deve ser refeito.
- `render_frames.py`: padrão `--modo video --backend gpu` (ANGLE/D3D11; `--angle gl|vulkan` disponível). `--backend swiftshader`
  é a referência bit a bit do piloto; `--modo frames --saida-frames <pasta>` grava PNGs (legado). `--shots C,E` renderiza só alguns shots.
- `montar_final.py` usa `clipes_3d/3d_<shot>.mp4` se existir (valida resolução, codec, pix_fmt e nº de quadros); senão cai para
  `frames/3d_<shot>_%04d.png`. `--clipes-3d-dir` e `--frames-dir` forçam um dos caminhos; `--saida`, `--saida-tempos` redirecionam as saídas.
- `qc_final.py` compara com o esperado pelo roteiro (1280×720, 30 fps, H.264 yuv420p, AAC, nº de quadros ±1, durações, volume).
- `consolidar_tempos.py` gera `tempos.json` (áudio, 3D, H3, montagem, parede). Funciona também sem `clipes_h3/` (episódio sem H3).
- Limpeza: `clipes_3d/` e `frames/` podem ser apagados depois de aprovado o `final.mp4` (o roteiro + `final.mp4` + tempos bastam
  para publicar; para regravar, rode de novo o render). O piloto ep001 mantém `frames/` (366 MB) como referência.

---

## 8. Publicação e pendências conhecidas

Ainda **não** implementado no pipeline (próximos passos, não bloqueiam a produção manual):
- geração de legendas `.srt` a partir da narração/duração das falas;
- thumbnail e cartela de fontes dentro do vídeo (o rodapé do motor 3D aceita um texto curto, ex.: "fontes e contas na descrição");
- componentes 3D genéricos (gráficos, comparações, linha do tempo, quiz);
- decisão sobre voz/TTS para monetização (o `edge-tts` é um serviço não oficial da Microsoft; alternativa: voz própria ou TTS com licença comercial);
- validação ponta a ponta do `gerar_h3.py` no primeiro clipe novo (no piloto ele só foi usado como wrapper; ver registro).

Boas práticas de publicação: descrever as fontes (links de `fontes.json`) e as contas/valores derivados na descrição; manter o
`fontes.json` e o `validacao_fontes.json` no episódio; citar a data de acesso das fontes quando o dado for recente.
