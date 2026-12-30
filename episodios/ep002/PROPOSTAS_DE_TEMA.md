# Passo 3 — Propostas de tema (3 caminhos)

Gerado com `py pipeline/fontes.py feeds` em **29/12/2026** (pauta quente = item recente do feed; a afirmação
final do roteiro ainda precisa ser conferida na fonte primária e registrada em `fontes.json`).

---

## Tema A — Apollo e a origem da água dos oceanos ⭐ (recomendado)

**Pergunta provocativa:** *"E se a água dos seus oceanos não veio de aqui? O que as rochas da Apollo guardam há 50 anos?"*
(variação curta: *"Por que as rochas da Apollo estão reescrevendo a história dos oceanos da Terra?"*)

- **Pauta (quente):** dois itens do ScienceDaily nesta semana —
  "Decades-old Apollo Moon rocks are rewriting the story of Earth's oceans" (29/12) e
  "Moon rocks sealed since 1972 reveal a chemical signature unlike anything on Earth" (22/12).
  https://www.sciencedaily.com/releases/2026/12/261217201322.htm
  https://www.sciencedaily.com/releases/2026/12/261222065140.htm
- **Hipótese do episódio:** meteoritos ricos em água entregues há mais de 4 bilhões de anos não teriam
  fornecido a maior parte da água dos oceanos; a origem pode estar no magma lunar / colisão que formou a Lua.
- **Por que é bom para o Canal 2:**
  - Gancho visual fortíssimo para o H3 (colisão Theia → formação da Lua, meteoritos atingindo a Terra primitiva).
  - Conexão direta com o piloto aprovado (ep001 é sobre a Lua) → série natural, mesma família de temas.
  - Escala comparável (Terra × Lua × distância) — casa com os componentes 3D que o motor já tem,
    sem depender de componentes novos.
- **Risco:** número-chave (percentual da água que NÃO veio de meteoritos) ainda precisa ser verificado no
  artigo primário; antes disso o roteiro fica em `a_revisar`.

## Tema B — Eritritol: o adoçante "seguro" que pode aumentar o risco de AVC

**Pergunta provocativa:** *"Por que o adoçante que os médicos recomendam pode estar escondendo um risco ao seu coração?"*

- **Pauta (quente):** ScienceDaily 29/12 — "Popular sugar substitute linked to brain cell damage and increased
  stroke risk" (efeitos do eritritol em função de vasos e capacidade de quebrar coágulos, em modelos laboratoriais).
  https://www.sciencedaily.com/releases/2026/12/261220230338.htm
- **Por que é bom:** apelo imediato (todo mundo já viu o pacote de eritritol); dá para montar gráficos de
  comparação de risco e escala de dose.
- **Contra:** é estudo **de laboratório** (pré-clínico) — o roteiro precisaria de muita cautela ("pode",
  "em modelos de laboratorio"), o que torna a narrativa menos satisfatória; e exige componentes 3D de
  gráfico/barras que **ainda não existem** no motor (item em aberto do Passo 2).

## Tema C — Cérebro de mice: uma proteína que limpa as placas de Alzheimer

**Pergunta provocativa:** *"E se o seu cérebro já tiver o 'equipamento de faxina' embutido contra o Alzheimer?"*

- **Pauta (quente):** ScienceDaily 21/12 — "Boosting one protein helps the brain clear its own Alzheimer's
  plaques" (mecanismo de limpeza por células de suporte, preservando função cognitiva em mice).
  https://www.sciencedaily.com/releases/2026/12/261221073127.htm
- **Por que é bom:** tema de saúde com alto interesse; boa oportunidade de validar fonte primária no PubMed.
- **Contra:** resultado em **mice** — de novo, narrativa mais difícil de fechar sem promessas exageradas;
  visual de "placas e faxina neural" é mais abstrato para o H3 e para as cenas 3D disponíveis.

---

## Veredito

**Tema A** é o caminho mais barato e mais alinhado: pauta quente (2 itens esta semana), sequência natural do
piloto, H3 com impacto visual óbvio e cenas 3D que funcionam com o que o motor já faz (órbita, escala Terra×Lua,
cards de dados) + os 3 componentes genéricos propostos na prévia (`episodios/ep002/PRREVIA_ROTEIRO_ep002.md`).

A decisão final é sua: me diga "A", "B" ou "C" (ou outra variação de título) e eu começo pelo
`fontes.py iniciar` + pesquisa na fonte primária.
