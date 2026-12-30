# PRÉVIA DO ROTEIRO — ep002 (alvo ~7 min) · Tema A

> **Status: PRÉVIA — não é o `roteiro.json` final.** Este arquivo é o esqueleto editorial para aprovação.
> Os textos de narração abaixo são aproximações para estimar duração (~3,0–3,3 palavras/s na voz
> `pt-BR-FranciscaNeural` +12–22%). Todos os números estão marcados `(a verificar)` até a conferência na
> fonte primária e registro em `fontes.json`.

## Título em teste
**"E se a água dos seus oceanos não veio daqui? O segredo guardado nas rochas da Apollo"**
(variação: *"Por que as rochas da Apollo estão reescrevendo a história dos oceanos da Terra?"*)

- **Tema:** astronomia / ciência planetária
- **Duração alvo:** ~7 min (janela 6–8 min)
- **Pauta de origem:** ScienceDaily 29/12 e 22/12/2026 (amostras Apollo 17; assinatura de enxofre e origem da água)
- **Orçamento H3:** **4 clipes** (~17,6 min de máquina só de H3) + ~4 min de 3D/áudio/montagem ≈ **~21 min de máquina**

---

## Blocos e cenas (5 blocos do guia editorial)

| Bloco | Janela (alvo 7 min) | Cenas | Componentes visuais 3D |
|---|---|---|---|
| 1. Gancho | 0:00–0:21 | `gancho_h3` (H3 #1), `gancho_3d` | texto de pergunta + 1 card de dados |
| 2. Contexto | 0:21–1:24 | `contexto_3d` | **texto de dados** (card: volume dos oceanos) + comparativo Terra×Lua |
| 3. Mecanismo | 1:24–4:12 | `mecanismo_1`, `mecanismo_2`, `mecanismo_3`, (H3 #2 curto opcional) | **comparação de escala** (meteorito × Terra), **gráfico** (aportação x tempo), **linha do tempo** |
| 4. Virada | 4:12–5:36 | `virada_h3` (H3 #3), `virada_3d`, `virada_h3b` (H3 #4 opcional) | banner + card da virada |
| 5. Conclusão | 5:36–7:00 | `conclusao_3d` | resumo em 3 frases + pergunta para comentários |

Total: **4 clipes H3** (máximo pedido) · **8 cenas 3D** (~250 s de 3D ≈ 7,5 min de render GPU a ~19,5 fps).

---

## Bloco 1 — Gancho (0:00–0:21)

### Cena `gancho_h3` — H3 #1 (0:00–6,0 s) ★ melhor clipe do episódio
- **Visual H3 (prompt):** chuva de meteoritos incandescentes atingindo um oceano primordial visto do espaço
  noite, com relâmpagos na nuvem de impacto e uma Lua grande e brilhante no céu. Sem textos, sem placas.
- **Narração (g1, ~6 s):** *"Este oceano existe há quatro bilhões de anos. Mas a água dele pode não ser
  daqui."*
- **Obs:** offset 0,15 s; áudio nativo do H3 descartado.

### Cena `gancho_3d` (shot C, ~15 s) — **texto de dados**
- `titulo_html`: "E se a água dos seus oceanos <span class=\"destaque\">não veio daqui?</span>"
- `chamada`: "o segredo está em 382 kg de rocha"
- **numeros_animados:**
  - n1 "água nos oceanos da Terra" → valor 1,335 ×10⁹ km³ `(a verificar)` (t 0,6–2,2)
  - n2 "amostras trazidas pela Apollo 17" → 382 kg `(a verificar)` (t 2,8–4,2)
- **motor:** corpo central `terra` + satélite `lua` com órbita; banner final "a pergunta deste vídeo".
- **Narração (g2, ~8 s):** "Num dos maiores cofres da história da ciência há trezentos e oitenta e dois
  quilos de rocha lunar, lacrados desde 1972."
- **Narração (g3, ~5 s):** "Em sete minutos, você vai entender por que elas estão mudando a história da água."

## Bloco 2 — Contexto (0:21–1:24)

### Cena `contexto_3d` (shot D, ~60 s) — **comparativo de escala Terra × Lua** + **card de dados**
- `titulo`: "Um oceano do tamanho de... quê?"
- **numeros_animados:**
  - n1 "volume dos oceanos" → 1,335 ×10⁹ km³ `(a verificar)` (t 0,5–2,0)
  - n2 "raio da Terra" → 6.371 km (t 3,0–4,5) · n3 "raio da Lua" → 1.737 km (t 5,0–6,5)
- **motor:** Terra grande (escala 1,4) e Lua orbitando com rastro; câmera dolly afastando para dar a sensação
  de escala; órbita em azul. Anotações "Terra" e "Lua" nas setas.
- **Narração (c1, ~12 s):** "A água cobre mais de setenta por cento da superfície da Terra — um volume
  difícil de imaginar. Os cientistas sempre acharam que ela veio de fora, em meteoritos e cometas."
- **Narração (c2, ~10 s):** "Só que a Apollo 17 trouxe um material que não combina com essa história."
- **Narração (c3, ~14 s):** "Em 1972, a última missão tripulada à Lua trouxe trezentos e oitenta e dois
  quilos de rocha do Mar da Tranquilidade. Por décadas, essas amostras ficaram lacradas — e agora foram
  reabertas com equipamentos que não existiam quando elas voltaram."
- **Fontes a registrar:** NASA Apollo 17 (massa de amostras), dado de volume dos oceanos (fonte primária
  a definir — ex.: NOAA/Our World in Data).

## Bloco 3 — Mecanismo / dados (1:24–4:12)

### Cena `mecanismo_1` (shot E, ~50 s) — **comparação de escala: meteorito × Terra**
- `titulo`: "De onde vem a água? A tese dos meteoritos"
- **Visual 3D:** corpo central `cor` (marrom/avermelhado, "meteorito") aproximando de um corpo `terra`
  (recebimento de água); rastro representando a trajetória; 3 satélites? → **não** (limite do motor: 1 satélite)
  — usar 1 corpo "meteorito" + 1 Terra com órbita elíptica e câmera que acompanha.
- **numeros_animados:**
  - n1 "massa de água dos oceanos" → 1,335 ×10⁹ km³ `(a verificar)` (t 0,5–2,0)
  - n2 "quanto um meteorito típico entrega de água" → valor a verificar `(a verificar)` (t 3,0–5,0)
  - n3 "quantos meteoritos seriam necessários" → valor derivado `(a verificar)` (t 5,5–7,5)
- **Narração (m1, ~14 s):** "A tese era elegante: impactos de asteroides e cometas, ao longo de bilhões de
  anos, teriam entregue a água dos oceanos."
- **Narração (m2, ~16 s):** "O problema é quantitativo. [números da conferência: quanto cada tipo de
  meteorito carrega de água e quantos impactos seriam necessários — a calcular com a fonte primária]"
- **Narração (m3, ~10 s):** "Mas as rochas da Apollo apontam para outra coisa: o enxofre."

### Cena `mecanismo_2` (shot F, ~50 s) — **gráfico: enxofre nas amostras × expectativa**
- `titulo`: "O enxofre que não deveria estar aí"
- **Componente novo necessário:** gráfico de barras/linha simples (enxofre lunar vs. telúrico vs. meteorítico)
  — **aguardando aprovação do componente `grafico` (item 1 da lista de componentes)**. Alternativa sem
  componente novo: 3 cards `numeros_animados` (percentuais comparados) + banner.
- **numeros_animados (plano B sem componente):**
  - n1 "assinatura de enxofre nas amostras da Apollo 17" → anomalia descrita no artigo `(a verificar)`
  - n2 "expectativa para rochas lunares" → valor `(a verificar)`
- **Narração (m4, ~14 s):** "Análises recentes encontraram uma assinatura de enxofre nas amostras seladas
  que não existe em nada da Terra — e desafia o que esperávamos de rochas lunares."
- **Narração (m5, ~12 s):** "Duas explicações estão na mesa: uma atmosfera lunar antiga, ou a mesma
  colisão que formou a Lua."

### Cena `mecanismo_3` (shot G, ~50 s) — **linha do tempo** (componente novo, ver lista abaixo)
- `titulo`: "Quatro bilhões de anos em um minuto"
- **Componente novo necessário:** linha do tempo com marcos — formação da Lua (~4,5 bi), impacto Theia,
  entrega de água, Apollo 17 (1972), reanálise (2026). Alternativa sem componente: 4–5 cards sequenciais
  com datas + banner.
- **Narração (m6, ~15 s):** [linha do tempo narrada: o que aconteceu em cada marco, com as datas do
  artigo/fontes primárias]
- **Narração (m7, ~12 s):** "E é aqui que a história dá a volta que ninguém esperava."

### (Opcional) `mecanismo_uau` — H3 #2 curto (4 s) entre mecanismo e virada
- **Visual:** câmara de vácuo quebrando uma amostra lunar e revelando cristais brilhantes de enxofre.
- **Recomendação:** pular em uma primeira produção para ficar nos 4 clipes; adicionar depois se sobrar orçamento.

## Bloco 4 — Virada (4:12–5:36)

### Cena `virada_h3` — H3 #3 (4,12–~4:18)
- **Visual H3 (prompt):** plano fechado de uma colisão colossal entre dois planetas jovens, explosão de
  detritos em órbita formando rapidamente uma Lua incandescente. Sem textos.
- **Narração (v1, ~6 s):** "A resposta pode estar na maior catástrofe do sistema Terra-Lua."
- **Obs:** este é o clipe da surpresa; não usar H3 com números.

### Cena `virada_3d` (shot H, ~40 s) — banner + card da virada
- `titulo_html`: "A água pode ter nascido <span class=\"ciano\">da própria colisão</span>"
- **numeros_animados:**
  - n1 "data provável do impacto Theia" → ~(a verificar) `(a verificar)`
  - n2 "o que as amostras sugerem" → texto curto `(a verificar)`
- **Narração (v2, ~14 s):** "Há mais de quatro bilhões de anos, um planeta do tamanho de Marte — Theia —
  bateu na Terra. A colisão fundiu os dois e ejetou detritos que formaram a Lua."
- **Narração (v3, ~14 s):** "Se os minerais das amostras batem com essa história, a água dos oceanos pode
  ter vindo do próprio magma — ou dos materiais que restaram do impacto."

### Cena `virada_h3b` — H3 #4 opcional (~5 s) ou fundir com `virada_3d`
- **Visual:** detritos em órbita da Terra coalescendo em uma Lua jovem, com o oceano primordial abaixo.
- **Decisão:** incluir só se o orçamento de tempo de máquina permitir; senão a virada fica com 1 clipe H3
  (total de 3 e ~4 min a menos de máquina).

## Bloco 5 — Conclusão (5:36–7:00)

### Cena `conclusao_3d` (shot I, ~55 s) — resumo em 3 frases + pergunta
- `titulo`: "O oceano que talvez não seja daqui"
- `chamada` / narração final: **"E você? Bebe hoje a água de um impacto há 4 bilhões de anos?"**
- **numeros_animados (recap):** 2 cards rápidos com os números-chave do episódio.
- **motor:** Terra + Lua em órbita, câmera fechando (dolly in), paleta diferente das anteriores.
- **Narração (f1, ~15 s):** [resumo em 3 frases: a tese, a anomalia do enxofre, a virada do impacto]
- **Narração (f2, ~12 s):** "A ciência é assim: às vezes o segredo estava lacrado na estante há cinquenta
  anos. Comenta aqui: o que você acha — água de dentro ou de fora?"
- **rodapé:** "fontes e contas na descrição".

---

## Mapa de cenas 3D × componentes visuais

| Cena | Componente visual | Estado |
|---|---|---|
| `gancho_3d` | texto de dados (2 cards) | **já existe** (`numeros_animados`) |
| `contexto_3d` | comparativo de escala Terra×Lua + cards | **já existe** (corpo central + satélite + cards) |
| `mecanismo_1` | comparação de escala (meteorito × Terra) com números derivados | parcialmente (1 satélite; precisa de 2º corpo ou truque de escala) |
| `mecanismo_2` | gráfico (enxofre) | **NOVO — componente `grafico`** (plano B: cards) |
| `mecanismo_3` | linha do tempo | **NOVO — componente `linha_do_tempo`** (plano B: cards sequenciais) |
| `virada_3d` | banner + card | **já existe** |
| `conclusao_3d` | recap em cards + pergunta | **já existe** |

### Componentes genéricos necessários (proposta para o Passo 3)
1. **`grafico`** — barras/linha simples com rótulos (mecanismo_2); plano B sem código: cards.
2. **`linha_do_tempo`** — marcos datados (mecanismo_3); plano B sem código: cards sequenciais.
3. **`comparacao_escala`** — dois corpos com proporção real e legenda de escala (mecanismo_1);
   plano B sem código: usar a Terra (1,4) + um corpo `cor` menor (0,2) como "meteorito" na mesma cena.

**Decisão a tomar:** seguimos com os 3 componentes novos (trabalho de motor 3D antes da produção) ou
montamos o ep002 **intéiro com o plano B** (só cards + o que o motor já faz) e deixamos os componentes
para o ep003? Recomendo o plano B para não atrasar o primeiro episódio longo.

---

## Estimativa de duração e orçamento

| Item | Estimativa |
|---|---|
| Palavras faladas | ~1.150–1.250 (≈ 6,5–7 min de fala a ~3,0 palavras/s) |
| H3 | 4 clipes × ~4,4 min = **~17,6 min de máquina** |
| Render 3D (8 cenas, ~250 s ≈ 7.500 quadros a ~19,5 fps) | ~6,5 min |
| Áudio (TTS + música) + montagem + QC | ~2–3 min |
| **Total de máquina** | **~26–28 min** (com 3 clipes H3: ~22 min) |

> Nota: com 4 clipes o total fica levemente acima dos "20 min" pedidos — o H3 domina (~4,4 min/clipe).
> Para ficar abaixo de 20 min, o corte natural é o H3 #4 (opcional): 3 clipes ≈ 22 min… ou 2 clipes +
> render menor. Me diga o corte que prefere.

## Próximos passos após aprovação
1. Escolher título final (A ou variação).
2. `py pipeline/fontes.py iniciar --episodio ep002_agua_dos_oceanos --titulo "..."` + pesquisa na fonte
   primária (artigo/Notícias NASA/DOI) e preenchimento de `fontes.json` com status `verificado`.
3. Decidir componentes (plano A ou B) → escrever `roteiro.json` no modelo `docs/exemplos/roteiro_episodio_narracao.json`.
4. `gerar_audio.py` → `render_frames.py --teste` → render GPU → `montar_final.py` → `qc_final.py` → `fontes.py validar --checar-urls`.
