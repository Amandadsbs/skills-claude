# Componentes do mapa mental dinâmico

Tudo se escreve no bloco `CONTEÚDO DO MATERIAL` de `assets/modelo.html`.
Coordenadas em pixels do palco de 1920 por 1080. Fonte mínima de 17 px: abaixo
disso, o texto some na tela de quem assiste.

## Estrutura

### `ramos(lista)`

Define os ramos na ordem da apresentação, de 3 a 8, em sentido horário.

```js
ramos([
  { id: 'problema', cor: '#C2586B' },
  { id: 'solucao', cor: '#4B57B8', cel: 'ne' },  // cel é opcional
]);
```

Cada ramo ocupa uma célula de 1800 por 1000 em volta do centro. As células são
`o`, `no`, `n`, `ne`, `l`, `se`, `s` e `so`. A disposição padrão por quantidade
de ramos está em `DISPOSICAO`. Sugestão de cores:

| Papel do ramo | Cor |
|---|---|
| Caso, ponto de partida | `#343B6B` |
| Problema | `#C2586B` |
| Arquitetura, solução | `#4B57B8` |
| Automação, fluxo | `#3C7FA6` |
| Quem fez o quê | `#C98A1E` |
| Base, organização | `#5E9A4E` |
| Painel, resultado | `#7A5BB5` |
| Lição | `#1F2440` |

### `centro(olho, titulo)`

O nó do centro, que aparece no passo 1. `olho` é a linha pequena de cima, por
exemplo "Caso real · operação".
No título, `<strong>` destaca em amarelo.

### `topico(ramo, rotulo, titulo, frase, x, y, largura = 560)`

O cartão do ramo, ligado ao centro por um galho grosso. Com `rotulo` numérico,
aparece "Fase n". Posicione o tópico no lado da célula que olha para o centro.

### `no(ramo, passo, x, y, largura, html, opcoes)`

Qualquer nó. `passo` começa em 1 dentro do ramo. A largura `null` deixa o nó
crescer com o conteúdo.

| Opção | Efeito |
|---|---|
| `de: 'id'` | Linha que sai do nó `id` até este |
| `elo: 'id'` | Linha pontilhada, para ligar itens em sequência |
| `id: 'x'` | Nome do nó, para outros nós ligarem nele |
| `h: true` ou `v: true` | Força a linha a sair pela lateral ou por cima e por baixo |
| `atraso: ms` | Atraso de entrada, para itens do mesmo passo entrarem um a um |
| `r: '-2deg'` | Inclinação, só para notas adesivas |
| `cursor: 'pessoa'` | Cursor amarelo "Pessoa" neste passo |
| `ate: n` | O nó some depois do passo `n` e não entra no mapa inteiro |
| `cls: 'sobre'` | Fica por cima dos outros, para telas que se sobrepõem |

Partes de um nó que entram num passo posterior levam
`data-revela="ramo:passo"`, como a comparação com a leitura anterior do painel.

### `trilha(ramo, passoInicial, id, passos, opcoes)`

Sequência de cartões em que cada tecla leva um passo adiante. O cartão da vez
fica escuro e os anteriores ganham a borda verde. Devolve o próximo passo livre
do ramo, para o que vem depois da trilha.

```js
const proximo = trilha('fluxo', 1, 'tr', [
  // ícone, título, detalhe, texto do visor, rótulo do visor
  ['i-mail', 'Chega', 'Com o PDF e o XML', 'nota exemplo.pdf', 'Como chegou'],
]);
no('fluxo', proximo, 760, 640, 1020, '...', { de: 't-fluxo' });
```

Sem os dois últimos campos, a trilha não tem visor. Opções: `x`, `y`, `larg`,
`gap`, `visorY`, `visorW`, e `pronto`, o passo a partir do qual o visor fica
verde.

### `tela({ app, projeto, arquivos, lado, funcao, linhas, marca, rodape })`

Janela ilustrativa de uma ferramenta, com código e números de linha. Sempre
leva o selo "Ilustração, código simplificado". `marca` destaca linhas em
amarelo, contando a partir de 1. Use com `ate` e `cls: 'sobre'`, para a tela
aparecer só no passo da ferramenta:

```js
no('solucao', 2, 330, 425, 1300, tela({ ... }), { cls: 'sobre', de: 'so1', v: true, ate: 2 });
```

No código, marque `<span class="k">` para palavra-chave, `s` para texto, `f`
para função e `c` para comentário. Dentro do template literal, escreva a crase
como `&#96;` e o cifrão de interpolação como `&#36;`. Linha vazia é `''`.

## Peças de HTML

| Classe | Uso |
|---|---|
| `p.texto.grande` | Frase de abertura, com `<strong>` no trecho principal |
| `p.folha-txt` | Fato curto pendurado no tópico, com linha horizontal |
| `.card.escuro.pergunta` | Pergunta que conduz o mapa |
| `.card.passo` e `.passo.alto` | Etapa numerada |
| `.postit.rosa`, `.lima`, `.ambar` | Dor, ideia-chave, erro que virou regra |
| `.card.camada` | Camada de arquitetura, com `.ordem`, `.nome` e `.chips` |
| `.chip.ia`, `.pessoa`, `.script` | Quem faz cada coisa |
| `.mini` | Sequência curta de chips com setas |
| `.lista-check` | Lista com marcas de conferido |
| `.postit.ambar.erro` | Erro que virou regra, com `.rot` e `.regra` |
| `.pasta-no` | Pasta de uma árvore, `.auto` quando a automação mantém |
| `.card.montagem` | Lista numerada de como algo é montado |
| `.card.dash` e `.kpi` | Painel, sempre com `.fic` "Valores fictícios" |
| `.card.papel` | Papéis, como Arquiteta, Construtora e Analista |
| `.card.pedido` | Pedido para copiar, com o botão `#copiar` e `<mark>` nas partes trocáveis |

## Ícones

Ícones de traço já embutidos: `i-mail`, `i-code`, `i-folder`, `i-doc`,
`i-chart`, `i-brain`, `i-user`, `i-check`, `i-warn`, `i-search`, `i-clock`,
`i-tag`, `i-scan`, `i-repeat`, `i-copy`, `i-arrow`, `i-bulb`. Use
`ic('i-mail', 24)`. Para um ícone novo, acrescente um `<symbol>` com traço de
1,5, no mesmo estilo. Nunca use emoji.
