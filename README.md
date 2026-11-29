# dbv.pt

Página central dos projetos DBV, servida em **https://dbv.pt**. Liga a cada projeto, que vive no seu
próprio repositório:

| Projeto | Onde | Repositório |
|---|---|---|
| DBV Wiki | https://wiki.dbv.pt | `dbv-wiki` |
| Desbrava (missões em modo jogo, antes "Missões DBV") | https://desbrava.dbv.pt | `dbv-ranking` |
| DBV Forge (impressão 3D, loja no futuro) | encomendas por WhatsApp | (ainda sem site próprio) |
| Registo Virtual, Jogos | a caminho | — |

## Estrutura

```
site/              tudo o que é publicado, tal e qual (HTML estático, sem build)
  index.html
  robots.txt
  assets/          logótipos (SVG recortados ao conteúdo); desbrava/ tem capturas do Desbrava
```

A página é um carrossel com um slide por projeto (Wiki, Desbrava, Forge). Cada slide imita o aspeto do
próprio projeto e, quando fica ativo, a página inteira muda de tema (variáveis CSS em `[data-tema]` no
`<html>` e em cada slide). Os separadores no topo, as setas, os pontos e o deslizar no telemóvel mudam de
slide; o endereço fica com `#wiki`, `#desbrava` ou `#forge`, e esses links abrem logo no slide certo.

- Wiki: azul `#1F4E79`, vermelho `#9A2B2B`, fundo creme, Inter (o tema MUI do `dbv-wiki`).
- Desbrava: azul-marinho do `dbv-ranking` (`frontend/src/theme/colors.ts`), amarelo `#FFA624`, títulos em
  Press Start 2P, céu estrelado. As capturas em `assets/desbrava/` vêm de `frontend/public/landing` desse repo.
- Forge: oficina escura com a brasa laranja da marca e linhas de camada da impressão 3D, títulos em Barlow
  Condensed, montada como uma loja (peças com "Pedir" pelo WhatsApp) para crescer para loja a sério.

Para acrescentar um projeto: um separador no topo, um `<article class="slide" data-tema="..." data-cor="...">`
na `.pista`, um ponto em `.pontos` e um bloco de variáveis `[data-tema="..."]` no CSS.

A secção "Mais vistas na Wiki esta semana" é preenchida no browser a partir de
`https://wiki.dbv.pt/api/articles/top?period=week` (o CORS do wiki já aceita `https://dbv.pt`). Se a
API não responder, a secção fica escondida.

## Ver localmente

```
cd site
python -m http.server 8766
```

Abre http://127.0.0.1:8766. A secção da Wiki não aparece em local, porque a API só aceita pedidos
vindos de `dbv.pt`.

## Publicação

Por agora, o proxy (Caddy) que serve `dbv.pt` é o do repositório `dbv-wiki`, porque é ele que tem as
portas 80/443 da VPS. Esse Caddy monta a pasta `site/` deste repositório em `/srv-hub`, só de leitura:

- VPS: este repositório está em `/home/ubuntu/dbv-pt`, ao lado de `/home/ubuntu/dbv-wiki`.
- Publicar uma alteração: `cd /home/ubuntu/dbv-pt && git pull`. Não é preciso reconstruir nada.
- Em `dbv.pt` só `/`, `/robots.txt`, `/sitemap.xml` e `/assets/*` vêm daqui; `/ads.txt` vem do wiki e todos os
  outros caminhos redirecionam (301) para o mesmo caminho em `wiki.dbv.pt`, para não partir links
  antigos.

Quando houver mais projetos na VPS, o plano é passar o proxy para este repositório, já que o `dbv.pt` é
quem concentra tudo.
