# Swarm Assembler — sprite próprio

## Função e identidade

- Nome público / ID: Swarm Assembler / `fubeesgenetics_swarmassembler`
- Processo: Queen + drones + chip + Capture Pod → cápsula com enxame
- Reconhecer: **ovo/pressão âmbar** preso num berço metálico; escotilha hex da
  Queen à esquerda; magazine vertical de 3 hex de drones à direita; plinto com
  docas de pod/saída
- Família: aço frio + latão/âmbar (encapsular); silhueta **não** é o gabinete
  de 3 colunas do Hybridizer/Analyzer
- Silhueta dominante: cápsula oval vertical no berço (“Hive Encapsulation Cradle”)

## Geometria

- Ângulo: frente + lateral direita (magazine/plinto); sem face superior/inferior
- Base e pés: arestas inferiores horizontais; quatro pés na linha y=68–71
- Canvas: **64×72** mundo; ícone 20×20
- Ocupação: `spaces` **8×9**, `imagePosition` [0,0], `anchors` bottom
- Origem: `dualImage` relativo `swarmassembler.png`; shell no path absoluto
- Escala: 40×32 → 48×40 → 56×64 (caixa) → **64×72** (berço novo)

## Estados e overlays

| Estado | Partes | Notas |
| --- | --- | --- |
| Queen | `queenGlow` | Hex vazio na escotilha esquerda |
| Gauge 0–3 | `droneGlow1`–`3` | Magazine direita, baixo→cima |
| LED / pod / chip / output | `ledGlow`, `podDisplay`, `chipGlow`, `outputDisplay` | Plinto e soquete superiores |

- `shell` zLevel 0; overlays zLevel ≥ 1
- Sem `queenRim` / `queenCell` / `droneCell*`

## Referências de arte

- Prancha e PNGs: store do projeto `media/swarmassembler/reference-board-3x.png`
  e `media/swarmassembler/refs/` (vanilla Apex Pod / Pixel Compressor / Terramart,
  FU Apiary–Bee Station–Refuge, Analyzer / Hybridizer / Auto Refugee).
- Medidas: [SPRITE_SOURCES](SPRITE_SOURCES.md); estilo: Starbounder Guide:Art
  (4 tons, sem dither) + [STARBOUND_MACHINE_SPRITES](STARBOUND_MACHINE_SPRITES.md).
- Fluxo de tools: store
  `docs/assembler-art-tooling.md` (`/home/ubuntu/pixel-art-tools`).

## Entrega

- PNGs + `.animation` / `.object` em
  `FUBeesGenetics/objects/bees/fubeesgenetics/swarmassembler/`
- Método: Pillow + PixelForge (`hue_ramp`, `quality_audit`); RGBA 0/255
- Prévias: `media/swarmassembler/` no store do projeto
- QA: `quality_audit.py` no PNG; `run_checks.py`
- Conferência OpenStarbound pendente (PAK só via Action)
- SCRIPTING_PERFORMANCE: overlays declarativos; `setAnimationState` só ao mudar
