"""Avisos no canal privado da equipe: resumo do dia de manha e lembrete 1 hora antes do que esta marcado.

O canal e o webhook "da equipe", em Conexoes no painel. Sem ele, nao faz nada.
O que ja foi avisado fica em avisos.json, so com numeros de identificacao.
"""
import datetime as dt, json, time, urllib.request
from zoneinfo import ZoneInfo
from cofre import RAIZ, abrir

FUSO = ZoneInfo("America/Sao_Paulo")
HORA_DO_RESUMO = 10
NOMES = {"att": "Atualização", "meta": "Meta", "votacao": "Votação", "codigo": "Código", "post": "Post", "outro": "Lembrete"}

def linha(item):
    return "- " + item["texto"] + (f" ({item['quem']})" if item.get("quem") else "")

def domingo(dia):
    return dia - dt.timedelta(days=(dia.weekday() + 1) % 7)

def da_rotina(evento, dia):
    """O que esta na rotina deste dia e ainda nao foi ticado."""
    chave, indice = domingo(dia).isoformat(), (dia.weekday() + 1) % 7
    semana = evento["semanas"].get(chave, {})
    tarefas = [t for t in evento["rotina"] if t["dia"] == indice and t["id"] not in semana.get("fora", [])]
    tarefas += [t for t in semana.get("extras", []) if t["dia"] == indice]
    return [t for t in tarefas if not semana.get("feito", {}).get(t["id"])]

def marcados(evento, agora):
    """Itens da linha do tempo com data, mais a abertura e o fechamento da votacao desta semana e da proxima."""
    itens = [{"id": i["id"], "texto": f"{NOMES.get(i['tipo'], 'Lembrete')}: {i['titulo']}", "quem": i.get("quem"), "quando": dt.datetime.fromisoformat(i["quando"]).replace(tzinfo=FUSO)}
             for i in evento["linha"] if i.get("quando") and not i.get("feito")]
    v = evento["votacao"]
    if v["ligada"]:
        for semana in (0, 7):
            base = domingo(agora.date()) + dt.timedelta(days=semana)
            for nome, verbo in (("abre", "abre"), ("fecha", "fecha")):
                q = v[nome]
                quando = dt.datetime.combine(base + dt.timedelta(days=q["dia"]), dt.time(q["hora"], q["minuto"]), FUSO)
                itens.append({"id": f"voto-{nome}-{quando.date()}", "texto": f"A votação {verbo}: {' x '.join(v['opcoes'])}", "quem": None, "quando": quando})
    return itens

def montar(evento, agora, ja):
    """Devolve (mensagens, ids avisados)."""
    mensagens, novos, itens = [], [], marcados(evento, agora)
    for i in itens:
        falta = (i["quando"] - agora).total_seconds()
        if 0 < falta <= 3900 and i["id"] not in ja:
            mensagens.append(f"⏰ **Às {i['quando']:%H:%M}** {linha(i)[2:]}")
            novos.append(i["id"])
    resumo = f"resumo-{agora.date()}"
    if agora.hour >= HORA_DO_RESUMO and resumo not in ja:
        novos.append(resumo)
        hoje = [f"- {i['quando']:%H:%M} {linha(i)[2:]}" for i in sorted(itens, key=lambda i: i["quando"]) if i["quando"].date() == agora.date() and i["quando"] > agora]
        amanha = agora.date() + dt.timedelta(days=1)
        partes = [("Marcado pra hoje", hoje), ("Rotina de hoje", [linha(t) for t in da_rotina(evento, agora.date())]),
                  ("Amanhã", [f"- {i['quando']:%H:%M} {linha(i)[2:]}" for i in itens if i["quando"].date() == amanha] + [linha(t) for t in da_rotina(evento, amanha)])]
        texto = "\n".join(f"**{titulo}**\n" + "\n".join(l) for titulo, l in partes if l)
        if texto:
            mensagens.append("☀️ **Bom dia, equipe!**\n" + texto)
    return mensagens, novos

def main():
    evento = abrir("evento")
    webhook = evento["cofre"].get("webhookEquipe", "")
    if not webhook:
        print("sem canal da equipe")
        return
    arquivo = RAIZ / "avisos.json"
    ja = json.loads(arquivo.read_text()) if arquivo.exists() else []
    mensagens, novos = montar(evento, dt.datetime.now(FUSO), ja)
    for m in mensagens:
        pedido = urllib.request.Request(webhook + "?wait=true", json.dumps({"content": m[:1990], "allowed_mentions": {"parse": []}}).encode(),
            {"Content-Type": "application/json", "User-Agent": "PainelDoEvento (github, 2.0)"})
        urllib.request.urlopen(pedido, timeout=20).read()
        time.sleep(1)
    if novos:
        arquivo.write_text(json.dumps((ja + novos)[-200:]) + "\n")
    print(len(mensagens), "aviso(s)")

if __name__ == "__main__":
    main()
