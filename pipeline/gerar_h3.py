# -*- coding: utf-8 -*-
"""Roda 1 clipe MiniMax H3 headless via pipeline/gen_test.py e arquiva as saidas no episodio.

Uso (pode ser chamado com o py do sistema; internamente usa o Python do WanGP):
    py pipeline/gerar_h3.py --episodio ep001_por_que_a_lua_nao_cai \
        --settings clipes_h3/h3_settings.json --tag CANAL2_H3 --nome-saida h3_lua_orbita.mp4

- --settings: caminho relativo ao episodio (ou absoluto) do overlay JSON.
- --tag: prefixo dos arquivos de telemetria do gen_test.py (<tag>_events.jsonl, <tag>_mem.csv, ...).
- --nome-saida: nome do MP4 copiado para <episodio>/clipes_h3/ (padrao: h3_<tag>.mp4).
- Usa config/canal.json -> h3.python_wangp. Sem retry automatico.
- Registra SHA256 de wgp_config.json antes/depois (somente leitura; o wrapper nao altera o arquivo).
- Saidas em <episodio>/clipes_h3/: <tag>_*.{jsonl,csv,json}, h3_stdout.log, h3_wallclock.txt,
  h3_ambiente.txt, <nome-saida>.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import RAIZ, carregar_config, resolver_episodio


def sha256(p):
    p = Path(p)
    if not p.exists():
        return None
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest().upper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodio", default=None)
    ap.add_argument("--settings", default="clipes_h3/h3_settings.json")
    ap.add_argument("--tag", default="H3")
    ap.add_argument("--nome-saida", default=None)
    args = ap.parse_args()

    cfg = carregar_config()
    h3cfg = cfg["h3"]
    ep = resolver_episodio(args.episodio)
    clipes = ep / "clipes_h3"
    clipes.mkdir(exist_ok=True)
    settings = Path(args.settings)
    if not settings.is_absolute():
        settings = ep / settings
    settings = settings.resolve()
    if not settings.exists():
        raise SystemExit(f"ERRO: settings nao encontrado: {settings}")
    nome_saida = args.nome_saida or f"h3_{args.tag}.mp4"
    py_wangp = h3cfg["python_wangp"]
    if not Path(py_wangp).exists():
        raise SystemExit(f"ERRO: Python do WanGP nao encontrado: {py_wangp}")
    gen = AQUI / "gen_test.py"
    wgp_cfg = Path(h3cfg["app_root"]) / "wgp_config.json"
    hash_antes = sha256(wgp_cfg)

    env = os.environ.copy()
    env["WANGP_BENCH_APP_ROOT"] = h3cfg["app_root"]
    stdout_log = clipes / "h3_stdout.log"
    t0 = time.time()
    with stdout_log.open("wb") as logf:
        proc = subprocess.run([py_wangp, str(gen), "--settings", str(settings), "--tag", args.tag],
                              cwd=str(RAIZ), env=env, stdout=logf, stderr=subprocess.STDOUT)
    code = proc.returncode
    wall = time.time() - t0
    t_fim = datetime.now()
    t_ini = datetime.fromtimestamp(t0)
    hash_depois = sha256(wgp_cfg)

    # arquiva telemetria que o gen_test.py gravou em pipeline/
    moved = []
    for f in sorted(AQUI.glob(f"{args.tag}_*")):
        dest = clipes / f.name
        try:
            os.replace(f, dest)
        except OSError:
            shutil.copy2(f, dest)
            f.unlink()
        moved.append(f.name)

    (clipes / "h3_wallclock.txt").write_text(
        f"exit={code}\nwallclock_s={wall:.1f}\ninicio={t_ini.strftime('%H:%M:%S')}\n"
        f"fim={t_fim.strftime('%H:%M:%S')}\ntag={args.tag}\n", encoding="utf-8")
    (clipes / "h3_ambiente.txt").write_text(
        f"wgp_config={wgp_cfg}\nwgp_config_sha256_antes={hash_antes}\nwgp_config_sha256_depois={hash_depois}\n"
        f"gen_test_sha256={sha256(gen)}\npython_wangp={py_wangp}\nsettings={settings}\ntag={args.tag}\n",
        encoding="utf-8")
    if hash_antes != hash_depois:
        print(f"AVISO: wgp_config.json mudou durante a execucao! antes={hash_antes} depois={hash_depois}")

    if code == 0:
        summ_path = clipes / f"{args.tag}_summary.json"
        try:
            summ = json.loads(summ_path.read_text(encoding="utf-8"))
        except Exception:
            summ = {}
        files = [f for f in summ.get("generated_files", [])
                 if str(f).lower().endswith(".mp4") and Path(f).exists()]
        if files:
            shutil.copy2(files[-1], clipes / nome_saida)
            (clipes / "h3_resultado.txt").write_text(f"copiado: {files[-1]}\n", encoding="utf-8")
            print(f"MP4 copiado -> {clipes / nome_saida}")
        else:
            print("AVISO: sucesso reportado, mas nenhum MP4 encontrado em generated_files (ver summary).")
    print(f"H3 exit={code} wallclock={wall:.1f}s | telemetria arquivada: {len(moved)} arquivo(s)")
    return code


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
