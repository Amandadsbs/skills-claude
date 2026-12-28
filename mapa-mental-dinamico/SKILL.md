---
name: mapa-mental-dinamico
description: Cria um mapa mental dinâmico em HTML, um arquivo só, que se revela a cada tecla. Um nó central, de 3 a 8 ramos em volta, linhas que se desenham, câmera que desliza até o ramo da vez, cursor "IA" ou "Pessoa" e, no fim, o mapa inteiro. Use quando a pessoa pedir "mapa mental", "mapa dinâmico", "explicar um caso" ou "apresentar um processo" em tela. Não use para slides, vídeo ou página com rolagem.
---

# Mapa mental dinâmico

Uma página HTML de palco fixo, 1920 por 1080, que se ajusta à tela. Cada tecla revela
uma parte do mapa, e quem apresenta dá o ritmo. Abra `assets/modelo.html` no navegador
para ver o formato: o modelo explica a si mesmo.

## 1. Pergunte antes de escrever

Não deduza estas respostas. Pergunte as que faltarem, numa mensagem só.

1. **Uso e público.** Quem assiste e o que precisa sair sabendo.
2. **A mensagem central,** em uma frase. Ela vai no nó do centro.
3. **O ponto de partida.** Como era a rotina antes, contado por quem viveu. Arquivos e
   código mostram o que a solução fez, não como era antes.
4. **Origem dos dados.** Se vier de cliente, o material sai anonimizado.
5. **Onde salvar.**

## 2. Roteiro antes do código

Mostre o roteiro em tabela e espere a aprovação:

| Ramo | Passo | O que aparece | Componente | Cursor |
|---|---|---|---|---|
| O problema | 1 | O caminho do papel, cinco etapas | passos com elo | IA |
| O problema | 2 | Quatro dores | notas rosa | IA |

- **De 3 a 8 ramos.** Cada um responde a uma pergunta de quem assiste.
- **De 2 a 5 passos por ramo,** fora as trilhas. Cada passo acrescenta uma ideia.
- **Ferramenta que o público não conhece se mostra, não se descreve.** Use a tela
  ilustrativa, marcada como ilustração.
- **Nada avança sozinho.** Sequência de etapas vira trilha, um passo por tecla.
- **Decisão humana leva o cursor "Pessoa".** Todo o resto leva "IA".
- **Em aula, feche com algo para fazer agora,** como um pedido pronto para copiar.

## 3. Montar

1. Copie `assets/modelo.html` para o lugar combinado.
2. Troque só o bloco entre `CONTEÚDO DO MATERIAL` e `FIM DO CONTEÚDO`. O motor abaixo
   não muda. Os componentes estão em `references/componentes.md`.
3. Para usar as cores da pessoa, mude as variáveis do `:root`, no topo do arquivo.

O arquivo não depende de internet nem de outro arquivo.

## 4. Conferir no navegador antes de entregar

- cada ramo, passo a passo pela seta, e a volta pela seta esquerda;
- o cursor sem cobrir texto em nenhum passo;
- texto que não estoura o cartão e nós que não se sobrepõem;
- o último passo com o mapa inteiro;
- console sem erro.

## 5. Regras de conteúdo

- **Caso de cliente sai anonimizado:** sem nome, cidade, empresa ou sistema.
- **Número de cliente nunca entra.** Use valores fictícios com o selo "Valores fictícios".
- **Código na tela é resumo didático,** com o selo "Ilustração, código simplificado".
- **Nunca invente** preço, métrica ou resultado. Dado ausente aparece como traço.
- Frases curtas, verbos no presente.

## 6. Entregar

Basta mandar o arquivo. Seta para a direita, espaço, Enter ou dois cliques avançam.
Seta para a esquerda volta. Home e End vão ao início e ao fim. O endereço guarda o
passo, como `#12`.
