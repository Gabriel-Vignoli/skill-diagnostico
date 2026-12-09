#!/usr/bin/env python3
"""Ponte entre a skill /diagnostico e o dash da OAK (https://dash.oakagencia.com.br/api/diagnostico).

A chave pessoal (a mesma da skill de relatório) é lida de ~/.oak/report-key.txt, da variável
OAK_REPORT_KEY ou do arquivo em OAK_REPORT_KEY_FILE, e nunca é impressa.

  python diagnostico.py listar                          clientes do dash (slug e nome)
  python diagnostico.py rodar <slug> [--dias N]         últimos N dias fechados (padrão 7)
  python diagnostico.py rodar <slug> --de AAAA-MM-DD --ate AAAA-MM-DD
  ... --saida <pasta>                                   onde salvar a resposta completa
  ... --completo                                        imprime a resposta inteira

Sem --completo, imprime um resumo enxuto (módulos principais, campanhas e anúncios com as métricas
que importam) e salva a resposta inteira em <saida>/<slug>-<de>-<ate>.diagnostico.json.
Só biblioteca padrão. Sai com código 1 e a mensagem do dash quando algo dá errado.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

DEFAULT_KEY_FILE = Path.home() / ".oak" / "report-key.txt"
BASE = os.environ.get("OAK_DASH_URL", "https://dash.oakagencia.com.br").rstrip("/")

ERRORS = {
    401: "Chave inválida ou revogada. Gere outra na página Skills do dash.",
    403: None,  # o dash explica (chave sem dono ou sem acesso ao cliente)
    404: "Cliente não encontrado no dash. Confira o slug com: diagnostico.py listar",
    429: "Muitas tentativas com chave errada. Espere 15 minutos.",
}

# Métricas que entram no resumo de campanhas e anúncios.
KEY_METRICS = [
    "spend", "impressions", "clicks", "ctr", "cpc", "frequency",
    "conversions", "conversionvalue", "cost_per_conversion",
    "actions_lead", "leads", "cost_per_lead",
    "actions_purchase", "action_values_purchase",
]


def load_key():
    key = os.environ.get("OAK_REPORT_KEY", "").strip()
    f = Path(os.environ.get("OAK_REPORT_KEY_FILE", "").strip() or DEFAULT_KEY_FILE)
    if not key and f.exists():
        key = f.read_text(encoding="utf-8").strip()
    if not key:
        sys.exit(f"Falta a chave: salve-a em {DEFAULT_KEY_FILE} pela página Skills do dash.")
    return key


def get(path):
    req = urllib.request.Request(
        BASE + path,
        headers={"Authorization": "Bearer " + load_key(), "User-Agent": "oak-diagnostico/1"},
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read().decode("utf-8")).get("error", "")
        except Exception:
            msg = ""
        sys.exit(f"Erro {e.code}: {ERRORS.get(e.code) or msg or 'resposta inesperada do dash'}")
    except urllib.error.URLError as e:
        sys.exit(f"Sem acesso ao dash ({e.reason}). Confira a internet.")


def out(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=1))


def main_modules(mods):
    """Tira os detalhamentos (google_terms, ga4_channels, tray_ec...) quando o principal existe."""
    s = set(mods)
    return [m for m in mods if not ("_" in m and m.split("_")[0] in s)]


def pick(metricas):
    return {k: v for k, v in metricas.items() if k in KEY_METRICS}


def resumo(d):
    mods = main_modules(list(d.get("totais", {})))
    return {
        "cliente": d["cliente"],
        "periodo": d["periodo"],
        "totais": {m: d["totais"][m] for m in mods},
        "sinais": {m: d["sinais"][m] for m in mods if m in d.get("sinais", {})},
        "detalhes_disponiveis": sorted(set(d.get("totais", {})) - set(mods)),
        "diario": {m: d["diario"][m] for m in mods if m in d.get("diario", {})},
        "campanhas": {
            k: [{"nome": c["nome"], "metricas": pick(c["metricas"])} for c in v[:10]]
            for k, v in d.get("campanhas", {}).items()
        },
        "anuncios": {
            k: [
                {"nome": a["nome"], "campanha": a.get("campanha"), "metricas": pick(a["metricas"])}
                for a in v[:5]
            ]
            for k, v in d.get("anuncios", {}).items()
        },
        "conexoes": d.get("conexoes", []),
        "alertas": d.get("alertas", []),
        "metas": d.get("metas", []),
    }


def opt(args, name):
    if name in args:
        i = args.index(name)
        if i + 1 >= len(args):
            sys.exit(f"Falta o valor de {name}")
        return args[i + 1]
    return None


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    if cmd == "listar":
        data = get("/api/report/clients")
        out([{"slug": c["slug"], "nome": c["name"], "status": c.get("status")} for c in data["clients"]])
        return
    if cmd == "rodar":
        if not args or args[0].startswith("--"):
            sys.exit("Uso: diagnostico.py rodar <slug> [--dias N | --de AAAA-MM-DD --ate AAAA-MM-DD]")
        slug = args[0]
        q = {"client": slug}
        de, ate, dias = opt(args, "--de"), opt(args, "--ate"), opt(args, "--dias")
        if de or ate:
            q.update({"from": de or "", "to": ate or ""})
        elif dias:
            q["days"] = dias
        d = get("/api/diagnostico?" + urllib.parse.urlencode(q))
        p = d["periodo"]
        pasta = Path(opt(args, "--saida") or ".")
        pasta.mkdir(parents=True, exist_ok=True)
        arq = pasta / f"{slug}-{p['from']}-{p['to']}.diagnostico.json"
        arq.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        if "--completo" in args:
            out(d)
        else:
            r = resumo(d)
            r["arquivo_completo"] = str(arq.resolve())
            out(r)
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
