"""Solta um codigo relampago no Discord. Roda no GitHub Actions (.github/workflows/codigos.yml), com o segredo CHAVE_CODIGOS
(conteudo do chave_codigos.txt). O endereco do webhook vem do cofre do painel, ou do segredo DISCORD_WEBHOOK se existir.
Variavel SLOT: numero do slot para soltar na hora; vazia = decide sozinho se e quando soltar, pelas regras do painel.
"""
import datetime as dt, hashlib, hmac, json, os, random, time, urllib.request
from zoneinfo import ZoneInfo

RODADAS_POR_HORA = 2     # o workflow roda 2 vezes por hora
CORES = {"Comum": 0x8FA3B0, "Raro": 0x2D9CFF, "Épico": 0xB44DFF, "Lendário": 0xFFB020}

def codigo(chave, slot, agora, minutos, validas):
    troca = minutos * 60
    janela = int(agora) // troca
    mac = hmac.new(chave, f"SLOT_{slot}_{janela}".encode(), hashlib.sha256).digest()
    return f"{int.from_bytes(mac[:4], 'big') % 100_000_000:08d}", (janela + validas) * troca

def hora_de_soltar(robo, historico, agora, sorteio=random.random):
    hora = dt.datetime.fromtimestamp(agora, ZoneInfo("America/Sao_Paulo")).hour
    if not robo["ligado"] or not robo["horaInicio"] <= hora < robo["horaFim"]:
        return False
    if historico and agora - historico[-1]["quando"] < robo["minutosEntreCodigos"] * 60:
        return False
    rodadas = (robo["horaFim"] - robo["horaInicio"]) * RODADAS_POR_HORA
    return sorteio() < robo["porDia"] / rodadas

def main():
    from cofre import abrir, trancar
    evento, historico = abrir("evento"), abrir("historico")
    slots, agora, pedido = evento["slots"], time.time(), os.environ.get("SLOT", "").strip()
    if pedido:
        slot = int(pedido)
        if not 1 <= slot <= len(slots):
            raise SystemExit(f"slot {slot} nao existe")
    elif hora_de_soltar(evento["robo"], historico, agora):
        slot = random.choices(range(1, len(slots) + 1), weights=[s["peso"] for s in slots])[0]
    else:
        print("nada agora")
        return
    dados = slots[slot - 1]
    texto, expira = codigo(os.environ["CHAVE_CODIGOS"].strip().encode(), slot, agora, dados["minutos"], evento["codigos"]["janelasValidas"])
    webhook = os.environ.get("DISCORD_WEBHOOK", "").strip() or evento["cofre"]["webhook"]
    if not webhook:
        raise SystemExit("falta o webhook do Discord: coloque em Conexoes, no painel")
    corpo = {"embeds": [{"title": "CÓDIGO RELÂMPAGO!", "color": CORES.get(dados["raridade"], 0xFFFFFF),
        "description": f"# `{texto}`\n**{dados['raridade']}:** {dados['premio']}\nExpira <t:{expira}:R>"}]}
    pedido_http = urllib.request.Request(webhook + "?wait=true", json.dumps(corpo).encode(),
        {"Content-Type": "application/json", "User-Agent": "PainelDoEvento (github, 1.0)"})
    urllib.request.urlopen(pedido_http, timeout=20).read()
    historico.append({"quando": int(agora), "slot": slot, "premio": dados["premio"], "raridade": dados["raridade"], "codigo": texto, "expira": expira})
    trancar("historico", historico[-300:])
    print("soltei o slot", slot)

if __name__ == "__main__":
    main()
