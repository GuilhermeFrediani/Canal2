# -*- coding: utf-8 -*-
"""Fluxo de fontes do Canal 2: descobrir pautas em feeds confiaveis, checar na fonte primaria e validar fontes.json.

Subcomandos:
  feeds    Lista as noticias mais recentes dos portais de config/fontes_portais.json (com filtro opcional).
  pubmed   Busca artigos indexados no PubMed via NCBI E-utilities (titulo, periodo, data, DOI).
  iniciar  Cria <episodio>/fontes.json com o modelo vazio (para um episodio novo).
  validar  Valida o fontes.json de um episodio (campos obrigatorios, ids, cobertura das afirmacoes, URLs).

Exemplos:
  py pipeline/fontes.py feeds --busca lua --limite 5
  py pipeline/fontes.py feeds --portal nasa --portal physorg --limite 4
  py pipeline/fontes.py pubmed --termo "moon orbit tidal locking" --limite 5
  py pipeline/fontes.py iniciar --episodio ep002_exemplo
  py pipeline/fontes.py validar --episodio ep001_por_que_a_lua_nao_cai

Observacao: o feed e um ponto de partida (divulgacao). A afirmacao/numero do roteiro deve ser conferido na
fonte primaria (artigo, agencia espacial, orgao oficial) e registrado em fontes.json com URL, data de acesso
e status de verificacao. O script nao inventa fontes nem valida a veracidade do conteudo por si.
"""
import argparse
import html
import json
import pathlib
import re
import shutil
import ssl
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from canal_comum import RAIZ, carregar_config, escrever_json, ler_json, resolver_episodio

CFG_FONTES = RAIZ / "config" / "fontes_portais.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36 Canal2Pesquisa/1.0")
LIMITE_BYTES = 5_000_000


def baixar(url, timeout=25, limite=LIMITE_BYTES):
    """Baixa uma URL. Se o urllib falhar na cadeia de certificados, tenta curl (armazen de certificados do SO)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, "
                                                                          "application/json, text/xml, text/html, */*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(limite), r.geturl(), r.status
    except urllib.error.URLError as e:
        motivo = getattr(e, "reason", e)
        if isinstance(motivo, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(motivo):
            curl = shutil.which("curl")
            if not curl:
                raise
            p = subprocess.run([curl, "-sSL", "--max-time", str(timeout), "-A", UA, url], capture_output=True)
            if p.returncode != 0:
                raise RuntimeError(f"curl falhou ({p.returncode}): {p.stderr.decode('utf-8', 'replace')[:200]}")
            return p.stdout[:limite], url, 200
        raise


def _local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _limpar_texto(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()


def parse_feed(data):
    """Aceita RSS 2.0 e Atom; devolve lista de {titulo, link, data, resumo}."""
    txt = data.decode("utf-8", "replace").lstrip("\ufeff \t\r\n")
    if "</rss>" in txt:  # corta comentarios/HTML invalido depois do fechamento (ex.: ScienceDaily)
        txt = txt[:txt.rindex("</rss>") + len("</rss>")]
    raiz = ET.fromstring(txt)
    itens = []
    for e in raiz.iter():
        if _local(e.tag) not in ("item", "entry"):
            continue
        campos = {}
        for ch in list(e):
            nome = _local(ch.tag)
            if nome == "link" and ch.attrib.get("href"):
                campos.setdefault("link", ch.attrib["href"])
            elif ch.text and ch.text.strip():
                campos.setdefault(nome, ch.text.strip())
        itens.append({
            "titulo": _limpar_texto(campos.get("title", "")),
            "link": (campos.get("link") or campos.get("guid") or "").strip(),
            "data": campos.get("pubDate") or campos.get("published") or campos.get("updated") or "",
            "resumo": _limpar_texto(campos.get("description") or campos.get("summary") or "")[:280],
        })
    return itens


def cmd_feeds(args):
    cfg = ler_json(CFG_FONTES)
    feeds = cfg["feeds"]
    if args.portal:
        alvos = [f for f in feeds if f["id"] in args.portal]
        faltam = set(args.portal) - {f["id"] for f in alvos}
        if faltam:
            raise SystemExit(f"ERRO: portal desconhecido: {', '.join(sorted(faltam))} (opcoes: {[f['id'] for f in feeds]})")
    else:
        alvos = [f for f in feeds if f.get("ativo", True)]
    termos = [t.lower() for t in (args.busca or "").split() if t.strip()]
    saida = []
    erros = 0
    for f in alvos:
        if not f.get("ativo", True) and not args.portal:
            continue
        print(f"== {f['nome']} — {f['url']}", flush=True)
        try:
            data, final, status = baixar(f["url"], timeout=args.timeout)
            itens = parse_feed(data)
            if f["id"] == "sciencedaily":
                for it in itens:  # links do ScienceDaily as vezes vem relativos
                    if it["link"].startswith("/"):
                        it["link"] = "https://www.sciencedaily.com" + it["link"]
            if termos:
                itens = [it for it in itens if all(t in (it["titulo"] + " " + it["resumo"]).lower() for t in termos)]
            n_total = len(itens)
            itens = itens[:args.limite]
            print(f"   status {status} | {n_total} item(ns)" + (f" com filtro {termos}" if termos else "") +
                  (f" | mostrando {len(itens)}" if n_total > len(itens) else ""))
            for i, it in enumerate(itens, 1):
                print(f"   {i}. {it['titulo']}\n      {it['link']}\n      {it['data']}")
                if args.resumo and it["resumo"]:
                    print(f"      {it['resumo']}")
            if not itens:
                print("   (nenhum item)" + (" — filtro sem resultados" if termos and n_total == 0 else ""))
            saida.append({"portal": f["id"], "nome": f["nome"], "url": f["url"], "total_antes_filtro": n_total,
                          "itens": itens})
        except Exception as e:
            erros += 1
            print(f"   ERRO: {type(e).__name__}: {str(e)[:220]}")
            saida.append({"portal": f["id"], "nome": f["nome"], "url": f["url"], "erro": f"{type(e).__name__}: {str(e)[:220]}"})
        print()
    if args.json:
        escrever_json(pathlib.Path(args.json).resolve(), {"data": date.today().isoformat(), "busca": args.busca,
                                                          "resultados": saida})
        print("JSON:", pathlib.Path(args.json).resolve())
    if len(saida) == erros:
        print("ERRO: nenhum feed respondeu.")
        return 1
    return 0


def _eutils(cfg, qual, params):
    base = next(p for p in cfg["primarias"] if p["id"] == "pubmed")[qual]
    url = base + "?" + urllib.parse.urlencode({**params, "retmode": "json"})
    data, _, _ = baixar(url, timeout=30)
    return json.loads(data.decode("utf-8", "replace"))


def cmd_pubmed(args):
    cfg = ler_json(CFG_FONTES)
    r = _eutils(cfg, "esearch", {"db": "pubmed", "term": args.termo, "retmax": args.limite, "sort": args.ordem})
    ids = r.get("esearchresult", {}).get("idlist", [])
    total = r.get("esearchresult", {}).get("count", "0")
    print(f"PubMed: {args.termo!r} | {total} resultado(s) | mostrando {len(ids)}")
    artigos = []
    if ids:
        s = _eutils(cfg, "esummary", {"db": "pubmed", "id": ",".join(ids)})
        for pmid in ids:
            it = s.get("result", {}).get(pmid, {})
            doi = next((a.get("value") for a in it.get("articleids", []) if a.get("idtype") == "doi"), None)
            art = {"pmid": pmid, "titulo": it.get("title", ""), "revista": it.get("fulljournalname") or it.get("source", ""),
                   "data": it.get("pubdate", ""), "doi": doi,
                   "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                   "doi_url": f"https://doi.org/{doi}" if doi else None}
            artigos.append(art)
            print(f"  PMID {pmid} | {art['data']} | {art['revista']}\n    {art['titulo']}\n    {art['url']}" +
                  (f"\n    DOI: {art['doi_url']}" if doi else ""))
    if args.json:
        escrever_json(pathlib.Path(args.json).resolve(), {"termo": args.termo, "total": total, "artigos": artigos})
        print("JSON:", pathlib.Path(args.json).resolve())
    return 0


def modelo_fontes(episodio, titulo=""):
    hoje = date.today().isoformat()
    return {
        "episodio": episodio,
        "titulo": titulo,
        "atualizado_em": hoje,
        "nota": "Uma entrada por fonte; uma entrada por afirmacao/numero do roteiro. status: verificado | a_revisar | descartado.",
        "fontes": [
            {"id": "F1", "titulo": "", "autores": "", "ano": None, "veiculo": "", "tipo": "portal|artigo_primario|dados_oficiais|institucional|livro",
             "url": "", "doi": "", "acessado_em": hoje, "notas": ""}
        ],
        "afirmacoes": [
            {"id": "A1", "afirmacao": "", "valor": "", "unidade": "", "cena_id": "", "falas": [], "fontes": ["F1"],
             "status": "a_revisar", "observacao": "conferir valor/arredondamento na fonte primaria"}
        ],
    }


def cmd_iniciar(args):
    base = pathlib.Path(args.episodio)
    ep = base if base.is_absolute() else (RAIZ / "episodios" / args.episodio)
    ep.mkdir(parents=True, exist_ok=True)
    dest = ep / "fontes.json"
    if dest.exists() and not args.forcar:
        raise SystemExit(f"ERRO: ja existe {dest} (use --forcar para sobrescrever)")
    escrever_json(dest, modelo_fontes(ep.name, args.titulo or ""))
    print("fontes.json criado:", dest)
    return 0


def validar_fontes(dados, checar_urls=False, timeout=15):
    erros, avisos, urls = [], [], []
    if not isinstance(dados, dict):
        return ["arquivo nao e um objeto JSON"], [], []
    for k in ("fontes", "afirmacoes"):
        if not isinstance(dados.get(k), list):
            erros.append(f"campo obrigatorio ausente ou invalido: {k} (lista)")
    fontes = dados.get("fontes") if isinstance(dados.get("fontes"), list) else []
    afirms = dados.get("afirmacoes") if isinstance(dados.get("afirmacoes"), list) else []
    ids = {}
    for i, f in enumerate(fontes):
        rot = f"fontes[{i}]"
        fid = f.get("id")
        if not fid:
            erros.append(f"{rot}: id ausente")
        elif fid in ids:
            erros.append(f"{rot}: id repetido {fid!r}")
        else:
            ids[fid] = f
        for campo in ("titulo", "url", "tipo", "acessado_em"):
            if not f.get(campo):
                erros.append(f"{rot} ({fid or '?'}): campo obrigatorio ausente: {campo}")
        url = f.get("url") or ""
        if url and not re.match(r"^https?://", url):
            erros.append(f"{rot} ({fid or '?'}): url invalida: {url!r}")
        if f.get("acessado_em") and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(f["acessado_em"])):
            erros.append(f"{rot} ({fid or '?'}): acessado_em deve ser YYYY-MM-DD")
        if f.get("doi") and not re.match(r"^10\.\d{4,9}/\S+$", str(f["doi"])):
            avisos.append(f"{rot} ({fid or '?'}): doi com formato suspeito: {f['doi']!r}")
        if url:
            urls.append((fid or rot, url))
    if not fontes:
        avisos.append("nenhuma fonte cadastrada ainda")
    aids = set()
    for i, a in enumerate(afirms):
        rot = f"afirmacoes[{i}]"
        aid = a.get("id")
        if not aid:
            erros.append(f"{rot}: id ausente")
        elif aid in aids:
            erros.append(f"{rot}: id repetido {aid!r}")
        aids.add(aid)
        if not (a.get("afirmacao") or a.get("texto")):
            erros.append(f"{rot} ({aid or '?'}): campo obrigatorio ausente: afirmacao")
        fs = a.get("fontes")
        if not isinstance(fs, list) or not fs:
            erros.append(f"{rot} ({aid or '?'}): a afirmacao precisa citar ao menos uma fonte em 'fontes'")
        else:
            for fid in fs:
                if fid not in ids:
                    erros.append(f"{rot} ({aid or '?'}): cita fonte inexistente {fid!r}")
        if a.get("status") not in (None, "verificado", "a_revisar", "descartado"):
            erros.append(f"{rot} ({aid or '?'}): status invalido {a.get('status')!r}")
        if a.get("status") != "verificado":
            avisos.append(f"{rot} ({aid or '?'}): status {a.get('status') or 'ausente'!r} (nao verificado)")
        if re.search(r"\d", str(a.get("valor", ""))) and not str(a.get("unidade", "")).strip():
            avisos.append(f"{rot} ({aid or '?'}): valor numerico sem unidade")
    checagem = []
    if checar_urls:
        for fid, url in urls:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
                try:
                    with urllib.request.urlopen(req, timeout=timeout) as r:
                        status = r.status
                except urllib.error.URLError as e:
                    motivo = getattr(e, "reason", e)
                    if isinstance(motivo, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(motivo):
                        curl = shutil.which("curl")
                        p = subprocess.run([curl, "-sSL", "-o", "NUL", "-w", "%{http_code}", "--max-time", str(timeout), "-A", UA, url],
                                           capture_output=True, text=True)
                        status = int(p.stdout.strip() or 0)
                    else:
                        raise
                checagem.append({"fonte": fid, "url": url, "http": status, "ok": 200 <= status < 400})
                if not 200 <= status < 400:
                    avisos.append(f"URL {fid} respondeu HTTP {status}: {url}")
            except Exception as e:
                checagem.append({"fonte": fid, "url": url, "http": None, "ok": False, "erro": str(e)[:160]})
                avisos.append(f"URL {fid} nao respondeu ({type(e).__name__}: {str(e)[:100]}): {url}")
    return erros, avisos, checagem


def cmd_validar(args):
    if args.arquivo:
        arq = pathlib.Path(args.arquivo).resolve()
        ep = arq.parent
    else:
        ep = resolver_episodio(args.episodio)
        arq = ep / "fontes.json"
    if not arq.exists():
        raise SystemExit(f"ERRO: arquivo de fontes nao encontrado: {arq} (use 'fontes.py iniciar --episodio ...')")
    dados = ler_json(arq)
    erros, avisos, checagem = validar_fontes(dados, checar_urls=args.checar_urls)
    res = {"arquivo": str(arq), "ok": not erros, "fontes": len(dados.get("fontes", [])),
           "afirmacoes": len(dados.get("afirmacoes", [])), "erros": erros, "avisos": avisos, "checagem_urls": checagem}
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if not args.sem_gravar and not args.arquivo:
        escrever_json(ep / "validacao_fontes.json", res)
    print("FONTES:", "OK" if not erros else "FALHOU")
    return 0 if not erros else 1


def main():
    ap = argparse.ArgumentParser(description="Fluxo de fontes do Canal 2")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("feeds", help="lista itens recentes dos feeds confiaveis")
    f.add_argument("--portal", action="append", help="id do portal (pode repetir); padrao: todos os ativos")
    f.add_argument("--busca", default=None, help="filtra itens que contenham todas as palavras (titulo+resumo)")
    f.add_argument("--limite", type=int, default=6)
    f.add_argument("--resumo", action="store_true", help="mostra o resumo de cada item")
    f.add_argument("--timeout", type=int, default=25)
    f.add_argument("--json", default=None)
    f.set_defaults(func=cmd_feeds)
    pm = sub.add_parser("pubmed", help="busca artigos no PubMed (NCBI E-utilities)")
    pm.add_argument("--termo", required=True)
    pm.add_argument("--limite", type=int, default=5)
    pm.add_argument("--ordem", default="relevance", choices=["relevance", "pub_date", "most+recent"])
    pm.add_argument("--json", default=None)
    pm.set_defaults(func=cmd_pubmed)
    ini = sub.add_parser("iniciar", help="cria <episodio>/fontes.json modelo")
    ini.add_argument("--episodio", required=True)
    ini.add_argument("--titulo", default="")
    ini.add_argument("--forcar", action="store_true")
    ini.set_defaults(func=cmd_iniciar)
    v = sub.add_parser("validar", help="valida fontes.json de um episodio")
    v.add_argument("--episodio", default=None)
    v.add_argument("--arquivo", default=None)
    v.add_argument("--checar-urls", action="store_true")
    v.add_argument("--sem-gravar", action="store_true")
    v.set_defaults(func=cmd_validar)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
