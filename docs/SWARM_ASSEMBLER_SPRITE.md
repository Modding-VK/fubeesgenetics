# Swarm Assembler — sprite próprio

## Função e identidade

- Nome público / ID: Swarm Assembler / `fubeesgenetics_swarmassembler`
- Processo: Queen + drones + chip + Capture Pod → cápsula com enxame
- Reconhecer: **torre de pressão** com tubo de mel/âmbar dominante (linguagem
  Apex Pod), **alcovas hexagonais** da Queen + coluna de 3 hex de drones,
  plinto com **nicho/janela do Capture Pod** + doca de saída
- Família: aço do Analyzer + âmbar FU (Bee Station/Refuge); **não** gabinete
  Hybridizer de 3 colunas
- Silhueta dominante: cilindro vertical de encapsulação (“Honey Press Tower”),
  alto mas com proporções coerentes vs Analyzer / Apex Pod / Auto Refugee

## Geometria

- Ângulo: frente + lateral direita; sem face superior/inferior
- Base e pés: arestas inferiores horizontais; quatro pés na mesma linha
- Canvas: **56×64** (alto, balanceado vs Auto Refugee 64×80); ícone 20×20
- Ocupação: `spaces` **7×8**, `imagePosition` [0,0], `anchors` bottom
- Queen: hatch hex flat-top na asa esquerda; drones: 3 hex stacked à direita
- Capture Pod: janela retangular brass no plinto (overlay `podDisplay` @ 0.5)

## Referências permitidas (arte)

**Proibido** usar a textura própria / tip anterior do Swarm Assembler como
referência de estilo. Só:

| Fonte | Asset | Lição |
| --- | --- | --- |
| Vanilla | Apex Pod, Pixel Compressor, Furnace III, Terramart | Cápsula alta; chassis industrial |
| FU | Apiary, Bee Station, Bee Refuge | Âmbar/mel; peça dominante |
| Este mod | Analyzer, Hybridizer (contraste), Auto Refugee | Aço Analyzer; altura de referência; evitar layout Hybridizer |

Prancha: store `media/swarmassembler/reference-board-external-3x.png`,
`proportions-analyzer-apexpod-refugee-assembler-3x.png` e
`media/swarmassembler/refs/` (sem PNG do Assembler antigo).
Medidas: [SPRITE_SOURCES](SPRITE_SOURCES.md). Tools:
store `docs/assembler-art-tooling.md`.

## Estados e overlays

| Estado | Partes |
| --- | --- |
| Queen | `queenGlow` (hex alcove) |
| Gauge 0–3 | `droneGlow1`–`3` (baixo→cima, hex) |
| LED / pod / chip / output | `ledGlow`, `podDisplay` (Capture Pod 0.5), `chipGlow`, `outputDisplay` |

- `shell` zLevel 0; overlays zLevel ≥ 1
- Sem `queenRim` / `queenCell` / `droneCell*`

## Entrega

- Método: Pillow + PixelForge (`quality_audit`); RGBA 0/255; 4 tons/material
- Conferência OpenStarbound pendente (PAK só via Action)
