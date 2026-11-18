# Instagram @dbv.forge

O Instagram é a vitrine; **dbv.pt** é a central (link na bio).

## Bio

```
DBV Forge 🔥 | Desbravadores Portugal
🏕️ Wiki de especialidades e classes
🖨️ Impressão 3D para clubes e acampamentos
🎮 Apps e jogos para Desbravadores
👇 Tudo em dbv.pt
```
Link: `https://dbv.pt`

## Calendário — primeiras 4 semanas

Ritmo: **carrossel à terça e ao domingo** (Especialidade da semana) + **Reel do Forge à quinta** +
stories quase todos os dias. Hora: **20h–21h**, quando líderes e Desbravadores estão em casa.

**Sábado:** o público é adventista e muita gente não usa redes sociais do pôr do sol de sexta ao pôr
do sol de sábado. Não publicar nesse período (nem à sexta à noite); o domingo à noite rende mais.

| Data | Formato | Conteúdo | Ficheiros |
|---|---|---|---|
| Sáb 14/11 ✅ | Carrossel | Acampamento de Inverno (publicado) | `carrosseis/01-acampamento-de-inverno/` |
| Ter 17/11 20h ⏰ | Carrossel + story | Nós (carrossel programado para as 20h; story pela app) | `carrosseis/02-nos/` |
| Qui 19/11 20h ⏰ | Reel | "3 nós que todo o Desbravador tem de saber" (narrado); o timelapse do Forge passa para quando houver vídeo | `reels/01-tres-nos/` |
| Dom 22/11 | Carrossel + story | Astronomia | `carrosseis/03-astronomia/` |
| Ter 24/11 | Carrossel + story | Orientação | `carrosseis/04-orientacao/` |
| Qui 26/11 | Reel | Forge: "da ideia à peça" (modelo no ecrã → impressão → peça na mão) | precisa de vídeo teu |
| Dom 29/11 | Carrossel + story | próxima especialidade (gerar com `gerar.py`) | — |
| Ter 01/12 | Carrossel + story | próxima especialidade (gerar com `gerar.py`) | — |
| Qui 03/12 | Reel | Forge: peça de Natal para o clube | precisa de vídeo teu |

Cada pasta tem os slides `1.png` a `5.png`, a `legenda.txt` (legenda + hashtags), o `story.png` e o
`story-link.txt` com o endereço da especialidade na wiki.

## Stories

Story do carrossel (só pela app, porque o sticker de link não existe no computador):
1. Novo story → escolhe o `story.png` da galeria.
2. Sticker → **Link** → cola o endereço do `story-link.txt` → texto do botão: "Ver na Wiki".
3. Põe o sticker no espaço livre por baixo de "Requisitos completos e dicas na DBV Wiki 👇".
4. Opcional: sticker de **sondagem** "Já tens esta especialidade?" (Sim / A fazer / Ainda não).

Outros stories fáceis: bastidores da impressora (10 s a imprimir já chegam) e destaques fixos no
perfil: **Wiki**, **Forge**, **Encomendas**.

Agendar: os posts (carrosséis) agendam-se no instagram.com, no último passo, em "Programar conteúdo".
Os stories só se agendam pelo Meta Business Suite, com conta profissional ligada a
uma página do Facebook. Por agora publica-se à mão.

## Crescer

1. **Posts em colaboração (Collab)** com clubes e regiões: o post aparece nos dois perfis. Começa pelos
   clubes onde já conheces alguém.
2. **Oferece uma peça a um clube** em troca de um post a marcar a @dbv.forge.
3. **Eventos**: conteúdo antes de cada Camporí/evento regional, stories durante, repost dos clubes depois.
4. Responde a **todos** os comentários e mensagens nas primeiras semanas.
5. Segue e interage com clubes, líderes e regiões de Portugal (não comprar seguidores).

## Reels narrados (sem cara, só voz)

Para o lado da Wiki (especialidades, dicas). Os Reels do Forge continuam a precisar de vídeo real.

1. Acrescenta um reel em `reels.py`: cada segmento é uma fala + a cena que aparece durante essa fala.
   Ideal: 25–40 s, gancho na primeira frase, pergunta no fim para puxar comentários.
2. Com o Docker Desktop aberto: `python -I instagram/gerar_reel.py [pasta]`
   (precisa de `pip install edge-tts playwright` e do Google Chrome).
3. Sai `reels/<pasta>/reel.mp4` (1080x1920, voz `fr-FR-VivienneMultilingualNeural` (multilíngue, lê português; escolhida pelo autor) com legendas palavra a palavra),
   `capa.jpg`, `legenda.txt` e `roteiro.txt`. Publica-se/programa-se no instagram.com como um post.

Ao programar: corte **9:16** (o Instagram abre em 1:1), capa = `capa.jpg` ("Selecionar do computador")
e ligar **"Adicionar rótulo de IA"** (a voz é sintética e realista; a Meta pede o rótulo).

Música: se quiseres, junta um som do Instagram em volume baixo na app; o vídeo já tem a voz.

## Gerar mais carrosséis

1. Acrescenta um post em `posts.py` (slug da especialidade na wiki + textos dos slides).
2. `python -I instagram/gerar.py` (precisa do Google Chrome). Os PNG ficam em `carrosseis/`.

As insígnias e a área vêm da DBV Wiki e ficam em `_fonte/`.
