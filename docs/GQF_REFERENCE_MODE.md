# Genetic Queen Filter — modo de referência adaptativa

## Comportamento

- **aggressive** (padrão): ao aprovar uma rainha, cada traço em `gte`/`lte` copia o gene aprovado para a referência (comportamento histórico).
- **gradual**: cada traço em `gte`/`lte` move a referência no máximo **1 ponto exibido** na direção da rainha aprovada. Valores exibidos iguais permanecem iguais. Exemplos: production ref 28 e rainha 30 → 29; mutation 30 vs 30 → 30.

A primeira baseline continua copiando o perfil completo. Modos `ignore` / `eq` / `range` não usam este passo.

## Persistência e UI

- `storage.referenceMode` na máquina; default `aggressive` em saves antigos.
- Botão ao lado de Reset Profile; caption `Aggressive` / `Gradual`.
- Reset Profile **não** limpa o modo.
- Toggle via mensagem `fubeesgenetics.gqf.toggleReferenceMode`; a pane só atualiza o caption quando o modo muda.

## SCRIPTING_PERFORMANCE

- Sem novo loop, sem polling adicional, sem `scriptDelta` novo.
- Controlador: um ramo em `decide` + um handler de comando (só no clique).
- Interface: `widget.setText` do botão somente quando `referenceMode` muda; demais caches de texto inalterados.
- Sem medição de CPU no engine nesta entrega; evidência = contagens de mensagens/escritas nos testes U32/M53–M54.
