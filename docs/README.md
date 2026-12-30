# docs/

Documentação de apoio do Canal 2. O registro cumulativo do projeto fica em [`../REGISTRO_DO_PROJETO.md`](../REGISTRO_DO_PROJETO.md).

| Arquivo | O que é |
|---|---|
| [`GUIA_EDITORIAL.md`](GUIA_EDITORIAL.md) | Guia editorial e de produção (Passo 2): estrutura de 7–10 min em 5 blocos (gancho 0:00–0:30 com o melhor H3 nos primeiros 5 s, contexto 0:30–2:00, mecanismo 3D 2:00–6:00, virada 6:00–8:00 com 1–2 H3, conclusão 8:00–10:00), fluxo de fontes, checklist de checagem/arredondamento, orçamento de H3, campos de `motor` do 3D, timeline `narracao`, fluxo de produção e pendências |
| [`exemplos/roteiro_episodio_narracao.json`](exemplos/roteiro_episodio_narracao.json) | Modelo de `roteiro.json` no modo timeline `narracao` (8 cenas cobrindo os 5 blocos; campos comentados por `_nota`); validado contra `pipeline/timeline.py` |
| [`exemplos/fontes.json`](exemplos/fontes.json) | Modelo de `fontes.json` com fontes reais da NASA; validado com `pipeline/fontes.py validar --checar-urls` (OK, 1 aviso em A2 `a_revisar`) |
| [`TECNICAS_3D.md`](TECNICAS_3D.md) | Matriz de técnicas do motor (Passo 6): o que usar/evitar por tema — PBR, Fresnel, SSS, deslocamento, luzes, partículas, câmera, DOF, bloom, instâncias; presets de luz/materiais/movimento e o que ainda não foi implementado (reflexo planar, IK, flow map) |
| [`benchmarks/RESULTADOS.md`](benchmarks/RESULTADOS.md) | Resultados medidos do render 3D: custo por quadro por backend, fidelidade GPU x SwiftShader, ep001 completo em pipe (GPU 22,23 s x SwiftShader 116,97 s), determinismo, projeção para episódios longos e comandos para reproduzir |
| [`benchmarks/benchmark_gpu_20261229_144505.json`](benchmarks/benchmark_gpu_20261229_144505.json) | Saída bruta de `pipeline/benchmark_gpu.py` (45 quadros do shot A, 5 backends, fidelidade por quadro) |
| [`benchmarks/pipe_ep001_20261229.json`](benchmarks/pipe_ep001_20261229.json) | Comparação ponta a ponta em modo vídeo (pipe) + montagem + QC, GPU x SwiftShader, executada em pasta temporária |
| [`benchmarks/amostras/`](benchmarks/amostras/) | O mesmo quadro (shot A, t = 1,0 s) renderizado em SwiftShader, GPU D3D11, GL, Vulkan e GPU padrão |
