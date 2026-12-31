# Painel do evento do Steal a Sprite

Site da equipe: linha do tempo, rotina da semana, códigos relâmpago, meta, votação e números do mapa.
Tudo que é da equipe fica trancado (`*.cripto.json`) e só abre com a chave da equipe, a mesma do `chave_codigos.txt`.

## Ligar (uma pessoa, uma vez)

1. **Site:** Settings > Pages > Deploy from a branch > `main` / root.
2. **Robô:** Settings > Secrets and variables > Actions > New repository secret. Nome `CHAVE_CODIGOS`, valor = o conteúdo do `chave_codigos.txt`.
3. **Conexões:** abre o site, entra com a chave e preenche a aba Conexões (permissão do GitHub e webhooks do Discord).

As outras pessoas só precisam do link e da chave.

## O que cada parte faz

- `index.html` e `painel.js`: o site.
- `robo/soltar.py`: solta os códigos no Discord. `robo/avisos.py`: resumo do dia e lembretes no canal da equipe. Rodam 2 vezes por hora.
- `robo/mapa.py`: guarda os números públicos do mapa em `mapa.json`, de hora em hora.
- `robo/cofre.py`: abre e tranca os arquivos da equipe.

A ordem e os `minutos` dos slots são os mesmos do `codigos_relampago.verse`.

**Nunca suba o `chave_codigos.txt` pra cá.** Trocar a chave exige trancar os dois arquivos de novo com `robo/cofre.py` e mudar o Verse.
