"""Baixa os numeros publicos do mapa (API de dados do Fortnite, sem login) para mapa.json. Precisa do codigo da ilha em evento.json."""
import datetime as dt, json, pathlib, time, urllib.error, urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://api.fortnite.com/ecosystem/v1/islands/"

def baixar(caminho):
    pedido = urllib.request.Request(BASE + caminho, headers={"User-Agent": "PainelDoEvento (github, 1.0)", "Accept": "application/json"})
    return json.loads(urllib.request.urlopen(pedido, timeout=30).read())

ilha = json.loads((RAIZ / "evento.json").read_text(encoding="utf-8")).get("ilha", "").strip()
if not ilha:
    print("sem codigo da ilha em evento.json")
else:
    desde = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=6)).strftime("%Y-%m-%dT00:00:00.000Z")
    try:
        saida = {"ilha": ilha, "quando": int(time.time()), "dia": baixar(f"{ilha}/metrics/day?from={desde}"), "hora": baixar(f"{ilha}/metrics/hour")}
        (RAIZ / "mapa.json").write_text(json.dumps(saida, ensure_ascii=False) + "\n", encoding="utf-8")
        print("ok")
    except urllib.error.HTTPError as erro:
        raise SystemExit(f"a API respondeu {erro.code} para a ilha {ilha}")
