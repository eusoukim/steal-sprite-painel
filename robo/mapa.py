"""Guarda os numeros publicos do mapa (API de dados do Fortnite, sem login) em mapa.json.

A API so devolve os ultimos dias, entao cada rodada junta o que veio com o que ja estava guardado.
"""
import json, time, urllib.error, urllib.request
from cofre import RAIZ, abrir

BASE = "https://api.fortnite.com/ecosystem/v1/islands/"
DIAS, HORAS = 400, 24 * 21      # quanto guardar

def baixar(caminho):
    pedido = urllib.request.Request(BASE + caminho, headers={"User-Agent": "PainelDoEvento (github, 2.0)", "Accept": "application/json"})
    return json.loads(urllib.request.urlopen(pedido, timeout=30).read())

def juntar(guardado, resposta, limite):
    """guardado = {instante: {metrica: valor}}; valores vazios da API nao apagam nada."""
    for metrica, itens in resposta.items():
        for item in itens.get("intervals", []) if isinstance(itens, dict) else itens:
            for nome, valor in item.items():
                if nome != "timestamp" and valor is not None:
                    guardado.setdefault(item["timestamp"], {})[metrica if nome == "value" else nome] = valor
    return dict(sorted(guardado.items())[-limite:])

def main():
    ilha = abrir("evento").get("ilha", "").strip()
    if not ilha:
        print("sem codigo da ilha no painel")
        return
    arquivo = RAIZ / "mapa.json"
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    if dados.get("ilha") != ilha:
        dados = {"ilha": ilha, "dia": {}, "hora": {}}
    try:
        dados["dia"] = juntar(dados["dia"], baixar(f"{ilha}/metrics/day"), DIAS)
        dados["hora"] = juntar(dados["hora"], baixar(f"{ilha}/metrics/hour"), HORAS)
    except urllib.error.HTTPError as erro:
        raise SystemExit(f"a API respondeu {erro.code} para a ilha {ilha}")
    dados["quando"] = int(time.time())
    arquivo.write_text(json.dumps(dados, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(dados["dia"]), "dias e", len(dados["hora"]), "horas guardados")

if __name__ == "__main__":
    main()
