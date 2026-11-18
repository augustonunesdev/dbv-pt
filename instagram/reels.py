"""Reels narrados (sem cara, só voz). Gerar com:  python -I instagram/gerar_reel.py [pasta]

Cada segmento é uma fala + a cena que aparece enquanto ela dura. A "fala" é o que a voz diz; em
"troca" escreve-se como a legenda deve mostrar palavras que a voz tem de ler de outra maneira
(ex.: "dbv.pt" escreve-se "dê bê vê ponto pê tê" para a voz o dizer bem).

Cenas:
  ("capa", kicker, título)            insígnia da especialidade + título grande
  ("item", número, título, texto, chip)
  ("fim", pergunta, linha de baixo)   marca dbv.pt + endereço
"""

TROCA_COMUM = {"dê bê vê ponto pê tê": "dbv.pt"}

REELS = [
    {
        "pasta": "01-tres-nos",
        "slug": "nos",  # insígnia em _fonte/<slug>.png
        "voz": "fr-FR-VivienneMultilingualNeural",  # multilíngue: lê o texto em português
        "ritmo": "+8%",
        "segmentos": [
            ("Se só pudesses aprender três nós, tinham de ser estes.",
             ("capa", "Especialidade de Nós", "3 nós que todo o Desbravador tem de saber")),
            ("Um: o nó direito. Une duas cordas da mesma grossura. "
             "Mas atenção: não confies nele para segurar peso.",
             ("item", "1", "Nó direito", "Une duas cordas da mesma grossura",
              "⚠️ Não serve para segurar peso")),
            ("Dois: o lais de guia. Faz uma laçada que não corre nem aperta. "
             "É o nó dos resgates, por isso chamam-lhe o rei dos nós.",
             ("item", "2", "Lais de guia", "Faz uma laçada que não corre nem aperta",
              "👑 O rei dos nós")),
            ("Três: a volta de fiel. Prende a corda a um poste ou a uma estaca, "
             "e é com ela que começam as amarras nas construções.",
             ("item", "3", "Volta de fiel", "Prende a corda a um poste ou a uma estaca",
              "🪵 Começa as amarras")),
            ("Consegues fazer os três de olhos fechados? Diz nos comentários. "
             "Os requisitos da especialidade estão em dê bê vê ponto pê tê.",
             ("fim", "Fazes os três de olhos fechados?", "Requisitos completos da especialidade")),
        ],
        "legenda": (
            "🪢 3 nós que todo o Desbravador tem de saber: nó direito, lais de guia e volta de fiel.\n\n"
            "Guarda este Reel para treinares no próximo acampamento ⛺\n\n"
            "📖 Requisitos completos da especialidade de Nós em dbv.pt (link na bio).\n"
            "💬 Qual destes te custa mais? Diz nos comentários!\n\n"
            "#desbravadores #desbravadoresportugal #nos #nosdemarinheiro #especialidades "
            "#acampamento #aventura #pathfinders #dbv"
        ),
    },
]
