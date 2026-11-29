# Swarm Assembler — sprite próprio

## Função e identidade

- Nome público / ID: Swarm Assembler / `fubeesgenetics_swarmassembler`
- Processo: Queen + drones + chip + Capture Pod → cápsula com enxame
- Reconhecer: **prensa de favo** (Hex Press). A face mostra um hexágono
  grande da Queen sobre três hexágonos de drones. Embaixo, a boca da
  fornalha guarda o Capture Pod e a saída
- Família: aço do Analyzer + latão da Bee Station; veio de âmbar na
  lateral, no tom do FU. **Não** gabinete Hybridizer de 3 colunas e
  **não** tubo vertical de mel
- Silhueta dominante: bloco de prensa, frente larga e lateral direita,
  mais alto que o Analyzer e mais baixo que o Auto Refugee

## Geometria

- Ângulo: frente + lateral direita; sem face superior/inferior
- O topo é só a linha de luz da borda, na mesma altura na frente e na
  lateral. Não há tampo
- Base e pés: aresta inferior do corpo horizontal na passagem da
  lateral; quatro pés (dois na frente, dois na lateral) na mesma linha
- Canvas: **64×72**; ícone 20×20
- Ocupação: `spaces` **8×9**, `imagePosition` [0,0], `anchors` bottom
- Queen: hex flat-top no centro da face (topo e base planos, lados
  verticais, ombros de 1 px por linha). Cheio, desenha
  `swarmqueenbee.png` (cabeça à esquerda), `fullbright` false
- Drones: três hex flat-top na fileira de baixo da face;
  `swarmdronebee.png`, cabeça à esquerda
- Capture Pod: nicho brass 16×16 à esquerda da boca.
  `podDisplay` usa `capturepod.png` em escala 1
- Saída: nicho brass 16×16 à direita, `filledcapturepodicon.png` em escala 1
- Chip: nicho brass 16×16 na face lateral, `aichip.png` em escala 1.
  Sem retângulo ciano pintado

## Referências permitidas (arte)

**Proibido** usar a textura própria / tip anterior do Swarm Assembler como
referência de estilo. A comparação original/proposta serve só para revisão.

| Fonte | Asset | Lição |
| --- | --- | --- |
| Vanilla | Apex Pod, Pixel Compressor, Furnace III | Cápsula, prensa, boca |
| FU | Apiary, Bee Station, Bee Refuge | Âmbar/latão |
| Este mod | Analyzer, Hybridizer (contraste), Auto Refugee | Aço e escala; evitar o layout do Hybridizer |

Pranchas: store `media/swarmassembler/proposal-slots-64x72-4x.png`,
`armed-slots-64x72-4x.png`, `detail-slots-pod-chip-3x.png`,
`detail-queen-bee-8x.png`, `original-vs-slots-3x.png`.
Medidas: [SPRITE_SOURCES](SPRITE_SOURCES.md).

## Materiais

- Aço Analyzer: `(24,28,34)`, `(56,70,86)`, `(74,90,110)`, `(102,117,140)`, `(165,176,194)`
- Lateral recuada: `(18,22,28)`–`(82,98,119)`
- Latão Bee Station: `(120,86,0)`, `(160,114,0)`, `(214,155,0)`, `(255,210,64)`
- Alfa só 0 ou 255

## Estados e overlays

| Estado | Partes |
| --- | --- |
| Queen | `queenGlow` no hex da face |
| Gauge 0–3 | `droneGlow1`–`3` da esquerda para a direita |
| LED / pod / chip / output | `ledGlow`, `podDisplay`, `chipGlow`, `outputDisplay` |

- `shell` zLevel 0; overlays zLevel ≥ 1
- Sem `queenRim` / `queenCell` / `droneCell*`
- O lua não anima decoração. Só chama `setAnimationState` quando o valor muda. Sem polling novo

## Entrega

- Método: Pillow, RGBA 0/255, hex desenhado linha a linha sem buracos
- Conferência estática: larguras do hex, quatro pés na linha y=71, topo vazio acima de y=4, nichos interiores 16×16
- Conferência OpenStarbound pendente (PAK só via Action)
