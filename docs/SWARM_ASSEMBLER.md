# Swarm Assembler

Protótipo de desenvolvimento 3.0.4-dev. A pesquisa Swarm Encapsulation fica
depois de Genetic Stabilization. O blueprint é fabricado na Bee Station com
3 A.I. Chips, 8 Durasteel Bars, 5 Laser Diodes e 4 Reinforced Glass.
O ID de teste é `fubeesgenetics_swarmassembler`.

A 3.0.3-dev omitia `autoCloseCooldown` no objeto. O OpenStarbound chama
`configValue("autoCloseCooldown").toInt()` em `ContainerObject::containerOpen`
sem default; o valor nulo derrubava o cliente ao interagir. A 3.0.4-dev
define `openFrameIndex` 0, `frameCooldown` 1 e `autoCloseCooldown` 3600, como as
demais máquinas do addon. Só metadados estáticos; sem custo recorrente novo
de scripting.

## Fabricação

Entradas nas posições 0–5: Queen adulta, três pilhas de Drone, Capture Pod
vazia e A.I. Chip. O slot 6 recebe a cápsula preenchida. A máquina compara
a espécie e o genoma completo das abelhas. A identidade de espécie das
híbridas deriva dos dados das duas famílias e dos seus subtipos, conforme
o contrato de identidade do addon. A fabricação aceita estoques antigos
desde que o item carregue um genoma válido.

O botão **Encapsulate** reserva a Queen, a cápsula, o chip e o maior lote
completo disponível. Sobras permanecem nos slots. A fabricação dura 15
segundos de máquina carregada. A seta preenche em âmbar e uma saída ocupada
retém a cápsula pronta. Uma transferência incompleta devolve os ingredientes
retirados ou os conserva para nova tentativa quando o slot estiver livre.
Quebrar a máquina durante o processo devolve os ingredientes reservados.
Uma cápsula concluída aguardando espaço é solta como item.

O painel apresenta os atributos do lote antes dos bônus que o FU aplica
ao pet solto, como equipamento e coleiras. O resultado da prévia permanece
fixo durante a fabricação.

## Variante do monstro

O nome usa `Small [espécie] Swarm`, `Medium [espécie] Swarm` ou
`Large [espécie] Swarm`. As escalas iniciais são 100%, 115% e 130%, com
bônus de 0%, 10% e 20% nos cinco atributos. O tipo de dano e a paleta
seguem a espécie. Nas híbridas, seguem a família predominante. As paletas e
as afinidades por família são valores iniciais de balanceamento.

Cada atributo interpola entre seus valores base pela raiz quadrada do
valor bruto dividido por 1.295 e recebe o multiplicador do lote. Os limites
iniciais antes do bônus são 9–65 de dano por contato, 45–190 de vida máxima,
0–45 de proteção, 8–20 de velocidade de voo e 0–3 de regeneração.
O mergulho usa 1,5 vezes a velocidade do voo. Production governa dano,
Queen Lifespan a vida, Drone Toughness a proteção, Mutation Chance a
velocidade e Queen Breed Rate a regeneração.

A Filled Capture Pod guarda parâmetros resolvidos do monstro. O controlador
de voo, seguimento, contato e recolhimento vem do Starbound e do FU.
A animação do corpo copia o Nanobot Swarm só no nível de sprite: mesma grade
8×4 (`idle`/`fire`/`aggro`/`fire2`), path absoluto
`/monsters/fubeesgenetics/swarm/swarm.png:<aggro>idle.<frame>` (não
`<partImage>`) e partículas `hoverbikedownthrust`. A folha local `swarm.png` +
`swarm.frames` é **cópia binária** da folha FU `nanoswarm` (pin e hash blob em
`tools/upstream.json`), inclusive o chunk `tRNS` no índice 0.
`body.monsterpart` aponta o mesmo path absoluto na categoria
`fubeesgenetics_swarm` (para tags de `selectedParts`/retrato). A cápsula grava
`selectedParts`, `colorSwap` (`7a7a7a` → cor da espécie) e `capturable=true`.
Não se portam projéteis `hiveswarm`, IA nem movimento do Nanobot. Crédito da
folha: equipe FU (CC BY 4.0).

O Nanobot dispara projéteis `hiveswarm` a cada 0,1 s (nuvem visual/dano
elétrico). As bee swarms **não** copiam essa cadência: viola
[SCRIPTING_PERFORMANCE](SCRIPTING_PERFORMANCE.md). Em troca usam a folha de
8 frames, partículas `hoverbikedownthrust` e ferrões a cada 4–6 s.
O zumbido avulso usa um intervalo sorteado de 10 a 60 segundos. Cybernetic
usa os sons do Nanobot Swarm, e as outras espécies usam o zumbido de abelha
gigante do FU.

### Persistência e frames do corpo

- `62eb183`: monsterpart com path absoluto → `partImage` inválido (só partículas).
- `6539445`: path absoluto hardcoded na `.animation` → corpo visível mas **frame
  único** desde o spawn (folha/`.frames` não ciclavam como no Nanobot).
- `301128e`: folha local relativa + `<partImage>` + `loop=true`, mas um
  reencode 8-bit **sem `tRNS`** flattenou o campo transparente para branco
  opaco (quadrado com pontos; ciclo visualmente morto).
- `f5effe7`: cópia binária de `nanoswarm.png` (depth 2 + `tRNS` índice 0).
- Após alpha ok, o corpo ainda **congelava ~4 frames** no spawn/retrato: o
  `foundTargetActions` com `action-animate` → `aggro` e `animationTime: 0.6`
  tocava o estado uma vez e deixava o animator no último frame (retrato e
  mundo). Correção: `foundTargetActions` vazio; o estado `idle` continua em
  `loop`; `concurrentHostileActions` só liga a tag `aggro` (folha
  `aggroidle`→`aggro`) sem sair do ciclo. Sem projéteis `hiveswarm`.
- PAK `0a588b3` + vídeo 15-16-58: **sem freeze do cliente**; corpo ausente
  (só `hoverbikedownthrust` / disperse e depois volley de ferrões).
  `<partImage>` + monsterpart relativo não pintava a folha no pet
  encapsulado. Correção: path absoluto da folha local na `.animation` (como
  `6539445`, mas apontando `swarm.png`/`swarm.frames` próprios) e o mesmo
  path absoluto no `body.monsterpart`. O “Dispersing … stamen” do vídeo é
  texto flutuante no spawn; não há string correspondente neste mod.
- Paridade visual vs Nanobot no runtime: a folha `body` é a mesma (≈16 px/frame).
  Vídeo 15-53-39: Nanobot/Morbid = **dezenas de pontos independentes**, não a
  folha única; Orchid vermelho também usa sprites separados. O volume do
  Nanobot FU vem sobretudo dos projéteis `hiveswarm` a 0,1 s (física + dano).
  **Tradeoff (SCRIPTING_PERFORMANCE):** não portamos essa cadência. Em troca,
  emitters nativos (`swarmCloud` ~72/s, `swarmHalo` ~28/s, `flames` ~24/s) +
  particles ember próprias + ecos `bodyB`–`bodyE`. Sem script novo no pet; custo de
  partículas do engine, não de projéteis a 10 Hz. Ordem de grandeza ~75 motes
  simultâneos (rate×TTL; vídeo Nanobot cita dezenas–100+), CPU no jogo não
  medida.
- A cor da espécie entra na cápsula como `animationCustom.particleEmitters`
  (OpenStarbound faz `jsonMerge` disso no animator **uma vez**, ao criar o
  monstro). `colorSwap` só substitui cor em imagens de parte; o creator do
  ember já gravou a cor e não consulta o swap. A nuvem usa o RGB da espécie,
  o fleck fica em 45% e o halo mistura 28% de branco. `flames` reaproveita o
  movimento de `hoverbikedownthrust` com esse RGB. Cápsulas fabricadas antes
  disso continuam com o cinza/ouro/ciano gravado. Sem `spawnParticle` por
  frame e sem emitters ociosos extras. A leitura dos `.particle` ocorre na
  fabricação, com cache no script da estação. CPU no jogo não medida.

### Disparo de ferrão

Todos os enxames podem disparar um ferrão adicional sem interromper o
controlador de mergulho. A rajada sorteia de um a quatro ferrões e usa
uma formação de lançamento própria para cada quantidade. Cada origem é
orientada para o alvo e ajustada ao tamanho do enxame. A cor e a fonte de
dano seguem o tipo gravado na cápsula, incluindo o dano físico. O projétil
referencia a textura
Thornburst Stinger do FU.

Balanceamento inicial: 4 a 6 segundos entre rajadas e alcance de 3 a
18 blocos. A soma do dano bruto dos ferrões é 50% do dano bruto de
contato, antes da resistência do alvo. O temporizador usa a atualização
existente do pet. A verificação do alvo e da linha de tiro ocorre somente
quando o temporizador vence. Se a tentativa for bloqueada, o pet espera
1 segundo para tentar de novo. O dano real e a leitura visual da rajada
ainda precisam de teste no OpenStarbound.

## Arte do objeto e scripting

Carcaça e ícone próprios: `swarmassembler.png` (**64×72** RGBA, Hex Press — face em favo, nichos 16×16 do Capture Pod, da saída e do A.I. Chip com a textura real do item em escala 1) e `swarmassemblericon.png` (20×20). Ocupação `spaces` **8×9**. Overlays `queenGlow` / `droneGlow1`–`3` desenham abelhas locais com a cabeça à esquerda (`fullbright` false); LED/`podDisplay`/chip/output continuam declarativos. O lua do objeto não ganhou trabalho visual: continua só `setAnimationState` quando o estado muda.

A pane, no mesmo poll de 1 s, lê os slots 0–3 e, só quando a identidade da abelha muda, resolve `inventoryIcon` e cobre o ícone nativo com a folha espelhada (`?flipx`). Pod, chip e saída não são espelhados. A seta de trabalho é um PNG local 40×22 (corpo mais longo, cabeça menor); o recorte de progresso continua `floor(progress*40)` por 22 px. Isso não foi medido no engine.

`dualImage` / shell do animator apontam para esses PNGs. Os overlays de
estado são declarativos (abelha local, textura do item, LED FullBright);
o lua só chama `setAnimationState` quando o valor muda. Sem scripting
decorativo no objeto.

A estação tem um callback de mundo por cerca de um segundo com sete
leituras de slot por atualização normal. Mantém o cache limitado a quatro
espécimes e uma prévia e grava estados de animação somente quando mudam.
Na confirmação lê novamente os slots e cada item antes de reservar.
O painel aberto faz no máximo uma consulta de estado por segundo e altera
widgets somente quando o resultado muda. O zumbido usa a atualização
existente do monstro com um temporizador local e sem consultas ao mundo.
O banco de monstros gera o retrato uma vez por cápsula fabricada.

## Validação

Os testes de Lua cobrem compatibilidade de espécie e genoma, os três lotes,
nomes, botão com prévia desatualizada, reserva, rollback, retomada do ciclo
e entrega bloqueada. No OpenStarbound, conferir a pane e as camadas FullBright,
a soltura em passagens estreitas, o dano elemental, a cadência dos zumbidos,
o recolhimento e a cura da cápsula. Tempo de scripting no engine e
balanceamento de combate ainda precisam ser medidos.
