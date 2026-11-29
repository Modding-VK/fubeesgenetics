# Swarm Assembler — sprite próprio

## Função e identidade

- Nome público / ID: Swarm Assembler / `fubeesgenetics_swarmassembler`
- Processo: Queen + drones + chip + Capture Pod → cápsula com enxame
- Reconhecer: câmara-cápsula âmbar com “motes”, baía hex da Queen, três
  células de drone empilhadas, baías de pod/saída
- Família: metal da linha Analyzer/Hybridizer; acento mel/âmbar (encapsular)
- Silhueta dominante: cápsula vertical central

## Geometria

- Ângulo: frente + lateral direita (faixa escura); sem face superior/inferior
- Base e pés: arestas inferiores horizontais; quatro pés na linha y=31
- Canvas: 40×32 mundo; ícone 20×20
- Ocupação: `spaces` 5×4, `imagePosition` [0,0], `anchors` bottom
- Origem: `dualImage` relativo `swarmassembler.png`; shell do `.animation` no
  mesmo path absoluto do mod

## Entrega

- PNGs: `FUBeesGenetics/objects/bees/fubeesgenetics/swarmassembler/swarmassembler.png`,
  `swarmassemblericon.png`
- Método: Pillow (toolchain `/home/ubuntu/pixel-art-tools`), RGBA com alpha;
  prévias 4× em `/opt/cursor/artifacts/swarmassembler/`
- Inspeção: `pngcheck`/`identify`, bbox, pés alinhados
- Conferência no OpenStarbound ainda pendente (PAK só via Action)
- SCRIPTING_PERFORMANCE: só assets estáticos; LED/pod/chip/output como
  overlays pequenos. Sem queen*/drone* do Hybridizer — a folha já pinta as
  baías; esses overlays cobriam a cápsula âmbar (hooks escuros / células
  flutuantes). `shell` em zLevel 0; status em zLevel ≥ 1.
