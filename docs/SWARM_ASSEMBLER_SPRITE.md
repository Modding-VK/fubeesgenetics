# Swarm Assembler — sprite próprio

## Função e identidade

- Nome público / ID: Swarm Assembler / `fubeesgenetics_swarmassembler`
- Processo: Queen + drones + chip + Capture Pod → cápsula com enxame
- Reconhecer: câmara-cápsula âmbar alta com “motes”, baía hex vazia da Queen,
  três células hex vazias de drone empilhadas, baías de pod/saída
- Família: metal da linha Analyzer/Hybridizer; acento mel/âmbar (encapsular)
- Silhueta dominante: cápsula vertical central (máquina mais alta que larga)

## Geometria

- Ângulo: frente + lateral direita (faixa escura); sem face superior/inferior
- Base e pés: arestas inferiores horizontais; quatro pés na linha y=60–63
- Canvas: **56×64** mundo; ícone 20×20
- Ocupação: `spaces` **7×8**, `imagePosition` [0,0], `anchors` bottom
- Origem: `dualImage` relativo `swarmassembler.png`; shell do `.animation` no
  mesmo path absoluto do mod
- Histórico de escala: 40×32 → 48×40 → 56×64 (pedido de máquina maior/mais alta)

## Estados e overlays

| Estado | Partes | Notas |
| --- | --- | --- |
| Queen ausente / presente | `queenGlow` off / on | Glow âmbar no hex esquerdo; baía vazia na base |
| Gauge 0–3 | `droneGlow1`–`3` | Preenche de baixo para cima; células vazias na base |
| LED off / green / amber | `ledGlow` | Soquete escuro; green=READY, amber=WORKING |
| Pod / chip / output | `podDisplay`, `chipGlow`, `outputDisplay` | Ícones nos recessos; fora da cápsula |

- `shell` zLevel 0; overlays zLevel ≥ 1
- Sem `queenRim` / `queenCell` / `droneCell*` (cobriam a cápsula no 40×32)

## Entrega

- PNGs: `FUBeesGenetics/objects/bees/fubeesgenetics/swarmassembler/swarmassembler.png`,
  `swarmassemblericon.png`
- Método: Pillow (toolchain `/home/ubuntu/pixel-art-tools`), RGBA com alpha;
  prévias 4× em `/opt/cursor/artifacts/swarmassembler/` e
  `media/swarmassembler/` no store do projeto
- Inspeção: `pngcheck`/`identify`, bbox, pés alinhados, empty-vs-armed,
  comparação com 48×40
- Conferência no OpenStarbound ainda pendente (PAK só via Action)
- SCRIPTING_PERFORMANCE: só assets estáticos + `setAnimationState` no refresh
  existente quando o valor muda. Sem polling visual novo.
