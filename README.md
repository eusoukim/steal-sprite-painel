# Painel do evento do Steal a Sprite

Site do evento e robô que solta os códigos relâmpago no Discord.

## Ligar

1. **Site:** Settings > Pages > Deploy from a branch > `main` / root. Em conta grátis, o Pages só funciona com o repositório público.
2. **Segredos:** Settings > Secrets and variables > Actions > New repository secret
   - `CHAVE_CODIGOS`: o conteúdo do `chave_codigos.txt`
   - `DISCORD_WEBHOOK`: no Discord, Editar canal > Integrações > Webhooks > Copiar URL
3. **Robô:** em `evento.json`, troque `"ligado": false` por `true`.
4. **Números do mapa:** coloque o código da ilha em `"ilha"`, no `evento.json`.

## Usar

- Soltar um código na hora: botão Soltar no site, ou Actions > Códigos relâmpago > Run workflow, com o número do slot.
- Prêmios, chances, meta, votação e etapas: `evento.json`. A ordem e os `minutos` dos slots são os mesmos do `codigos_relampago.verse`.
- Horários do robô: `robo` no `evento.json` (`porDia` é uma média, o GitHub às vezes atrasa alguns minutos).

**Nunca suba o `chave_codigos.txt` pra cá.** Nada secreto fica neste repositório.
