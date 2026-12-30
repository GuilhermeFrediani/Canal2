# Roda 1 clipe MiniMax H3 (6 s) para o episodio ep001 usando o pipeline isolado do Canal2.
# Sem retry automatico. Uso: powershell -File episodios\ep001_por_que_a_lua_nao_cai\clipes_h3\rodar_h3.ps1
$ErrorActionPreference = 'Stop'
$ep = Split-Path -Parent $PSScriptRoot
$episodios = Split-Path -Parent $ep
$raiz = Split-Path -Parent $episodios
$nomeEp = Split-Path -Leaf $ep
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) { $exe = $py.Source } else { $exe = 'python' }
& $exe "$raiz\pipeline\gerar_h3.py" --episodio $nomeEp --settings 'clipes_h3\h3_settings.json' --tag 'CANAL2_H3' --nome-saida 'h3_lua_orbita.mp4'
exit $LASTEXITCODE
