# Técnicas de Three.js — quando usar, quando evitar (Passo 6)

Referência rápida do que o motor (`motor3d/cena.js` + `motor3d/cenas3d/`) sabe fazer, para escolher a técnica
certa por tema/cena no `roteiro.json` (`motor{...}`). Regra geral: **o padrão do canal é o visual cartoon/toon do
piloto**; as técnicas abaixo são camadas opt-in por cena, nunca ligadas em tudo ao mesmo tempo.

| Técnica | Quando usar | Quando evitar | No pipeline |
|---|---|---|---|
| Toon 4 faixas + contorno inverted-hull | padrão do canal (didático, legível) | cenas que pedem realismo de material (vidro/metal) | `material: "toon"` (padrão) |
| PBR (albedo/normal/roughness/metalness/AO) | maquinários, tecnologia, superfícies que precisam de reflexo real | fundo escuro sem environment (fica morto) | `material: "pbr"` + preset não-cósmico (ambiente PMREM) |
| Fresnel / Rim Light | destacar borda de qualquer objeto contra fundo escuro (astros, células, átomos, órgãos) | objetos claros sobre fundo claro (laboratório muito claro) | halo aditivo `fresnel`/`atmosfera` (padrão nos astros) |
| Espalhamento atmosférico | corpos com atmosfera (Terra) | Lua/corpos sem ar (vira bolha) | `atmosfera` só no corpo central tipo `terra` |
| SSS aproximado (transmission+thickness+sheen) | orgânicos translúcidos: pele, bactérias, líquidos, glóbulos | metais/opacos duros; excesso = gelatina | `material: "organico_fresnel"` (`materiais.js`) — não há SSS verdadeiro no WebGL do three.js; transmissão + contraluz aproxima |
| Deslocamento de vértice + ruído procedural | pulso biológico, membranas, ondas, matéria viva | estruturas rígidas (módulos, máquinas) e malhas de baixa subdivisão (vira serrilhado) | `deslocamento:{amplitude,frequencia,velocidade}` (uniforme de tempo determinístico) |
| Normal map / Bump / Roughness | relevo sob a luz solar (crateras, continentes, membranas) | superfícies cartoon lisas onde o relevo briga com a leitura | procedural a partir das texturas (padrão, exceto legado) |
| AO (occlusion) de contato | profundidade em estúdio/laboratório | resto do pipeline (sem atlas de UV2, o custo não compensa em 720p) | via sombras PCFSoft + `aoMap` aceito no PBR se houver mapa |
| Sombras suaves (PCFSoft) | astronautas/módulos/personagens sobre o chão | cenas só de astros orbitando (nada projeta) | ligadas (só `superficie`/`descida` projetam hoje) |
| Luzes práticas (PointLight) | brilho acolhedor localizado (microscópio, estúdio) | cena cósmica aberta (não há fonte local) | `pratica` dos presets de luz |
| Presets de luz por tema | padronizar o clima da cena | misturar preset com luz manual repetida | `preset_luz`: `cosmico` (padrão) \| `microscopio` \| `estudio_tech` \| `laboratorio` |
| HDRI / céu estelar | fundo cósmico com profundidade | temas de bancada (o fundo deve ser limpo) | estrelas + nebulosas procedurais; RoomEnvironment (PMREM) só como reflexo em PBR |
| Partículas paramétricas | poeira estelar, moléculas, fagulhas, dados, chuva de detritos | cenas limpas de diagrama (1 número, foco total) | `particulas{fluxo: deriva\|chuva\|dados, direcao, cor, tamanho, velocidade}` |
| Instâncias (`InstancedMesh`) | dezenas de objetos repetidos baratos (pedras, células, detritos) | poucos objetos únicos (não compensa a complexidade) | pedras da `superficie` |
| Câmera spring (mola) | qualquer dolly (elimina movimento robótico) | cortes secos intencionais (`cut_zoom` dispensa) | `camera_organica` (padrão), função pura de `t` (determinística) |
| Movimentos: flythrough / orbital_focus / cut_zoom | voo rasante contínuo / push-in girando / punch-in rápido | cenas de diagrama estático onde o olho precisa parar no número | `movimento_camera` |
| Ângulos: aberto/close/rasante/primeira_pessoa | variar o plano a cada corte (anti-loop) | repetir o mesmo ângulo 3× seguidas | `angulo` |
| DOF (BokehPass) | close-ups (microscópio, detalhe de superfície) puxando foco | planos abertos/didáticos (tudo deve estar legível) | `pos.dof{visivel,abertura,maxblur}` (opcional, foco automático no sujeito) |
| Desfoque de movimento (Afterimage) | câmera rápida / flythrough (sensação de velocidade) | cenas com texto/cards (o rastro suja a leitura) | `pos.desfoque_movimento{visivel,damp}` (opcional) |
| Bloom seletivo (threshold) | só emissivos: chama, visor, atmosfera, trilhas HDR | cena inteira clara (tudo vira neon) | padrão: strength 0,46, threshold 0,9, antes do ACES |
| ACESFilmic + vinheta/grão | sempre (filme do canal) | — | padrão no compositor |
| Reflexo planar / refração de água | **futuro** (cena tipo `superficie` com oceano/lago) | não existe cena de água no motor ainda | não implementado — usar `organico_fresnel` translúcido como aproximação até lá |
| Luz volumétrica | feixes em laboratório/microscópio | espaço aberto (não há meio) | não implementado (cone aditivo seria o fake; só se um tema pedir) |
| Cinemática inversa (IK) | **futuro** (braços de astronauta/alienígena articulados) | poses fixas simples (rotação de ombro basta) | não implementado — hoje pose + aceno procedural no `superficie` |
| Mapa de fluxo (flow map) | **futuro** (rios, sangue, lava em superfície) | qualquer outra cena (partículas resolvem) | não implementado; documentado para quando um tema pedir |

## Presets de luz (`motor.preset_luz`)

| Preset | Clima | Uso típico |
|---|---|---|
| `cosmico` (padrão) | 1 sol duro + contraluz azul + estrelas | espaço/orbitais (visual do piloto) |
| `microscopio` | fundo escuro, corte duro, rim ciano forte, prática magenta | célula, bactéria, molécula, átomo |
| `estudio_tech` | 3 pontos (chave quente, preenchimento frio, prática atrás), sombras suaves | maquinário, tecnologia, produto |
| `laboratorio` | difusa clara, ambiente alto, reflexos de PBR | bancada, química, transparência |

## Materiais (`motor.material` ou `universo.<corpo>.material`)

- `toon` (padrão): visual do canal, com relevo procedural.
- `pbr`: `MeshStandardMaterial` (albedo/normal/roughness/metalness/AO quando houver mapas) — pede preset não-cósmico para o ambiente refletir.
- `organico_fresnel`: `MeshPhysicalMaterial` com transmissão/espessura/sheen (SSS aproximado) + halo Fresnel; brilha sob contraluz dos presets `microscopio`/`estudio_tech`.
- `deslocamento{amplitude,frequencia,velocidade}`: ruído procedural nos vértices (qualquer material), determinístico em `t`.
