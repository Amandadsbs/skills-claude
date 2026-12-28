---
name: ganho-ia
description: Registra e resume quanto tempo cada tarefa levou com IA e quanto levaria sem ela. Use ao concluir qualquer tarefa não trivial, para registrar a estimativa de tempo manual. Use também quando a pessoa perguntar "quanto a IA me ajudou", "quanto tempo economizei", "resumo do mês", ou pedir para ajustar ou confirmar uma estimativa.
---

# Ganho com IA

Mede duas coisas por sessão do Claude Code:

- **Tempo com IA** é fato medido. O script lê o histórico da sessão e soma os
  intervalos entre mensagens. Pausa acima de 15 minutos não conta.
- **Tempo sem IA** é hipótese. Você estima ao fim da tarefa, com justificativa. Só
  vira dado confirmado quando a pessoa ajusta ou confirma.

O script é `scripts/ganho_ia.py`, nesta pasta. O registro fica só no computador da
pessoa, em `~/.claude/ganho-ia/registro.json`.

## Instalar

1. Copie esta pasta para `~/.claude/skills/ganho-ia`.
2. Junte ao `~/.claude/settings.json`, sem apagar o que já existe:

```json
{
  "hooks": {
    "SessionStart": [{ "hooks": [{ "type": "command", "command": "python3 ~/.claude/skills/ganho-ia/scripts/ganho_ia.py contexto" }] }],
    "SessionEnd": [{ "hooks": [{ "type": "command", "command": "python3 ~/.claude/skills/ganho-ia/scripts/ganho_ia.py registrar" }] }]
  }
}
```

O primeiro informa ao Claude o ID da sessão. O segundo mede o tempo ao encerrar.

## 1. Registrar ao concluir uma tarefa

O ID da sessão aparece no contexto, na linha `ganho-ia: o ID desta sessao e ...`.

Conta como tarefa: gerar documento, planilha, código, análise ou configuração. Não
conta: pergunta rápida ou conversa sem entrega.

```bash
python3 ~/.claude/skills/ganho-ia/scripts/ganho_ia.py estimar --sessao <ID> \
  --atividade "relatório mensal de vendas" --tipo documento --minutos 180 \
  --justificativa "reunir os dados, 60 min; analisar, 60 min; escrever e formatar, 60 min"
```

Tipos: `documento`, `planilha`, `analise`, `produto-design`, `codigo-automacao`,
`conteudo-marketing`, `organizacao`, `pesquisa`, `outro`.

Depois, diga numa linha a estimativa e como corrigir: "Registrei 3h sem IA para este
relatório. Se o número estiver errado, me diga o tempo real."

### Como estimar

A pergunta é: quanto tempo a pessoa levaria para entregar **o mesmo resultado, com a
mesma qualidade**, sem IA, com as ferramentas que já tem?

1. Divida a entrega nas etapas que seriam feitas à mão: ler, pesquisar, calcular,
   escrever, formatar, revisar e testar.
2. Estime cada etapa pensando em alguém que já domina o assunto.
3. Some as etapas. Essa soma é a justificativa.
4. Na dúvida entre dois números, registre o menor. Estimativa inflada tira o valor do
   indicador.
5. Se a tarefa não seria feita sem IA, estime mesmo assim e escreva "não seria feita
   sem IA" no começo da justificativa.
6. Se já houver uma tarefa parecida e confirmada, use o tempo dela como base.

### Privacidade

Use sempre termo genérico na descrição. Nunca escreva nome de cliente, documento
pessoal ou valor. O script recusa CPF, CNPJ e valor em reais, mas não reconhece nome.

## 2. Ajustar ou confirmar

```bash
python3 ~/.claude/skills/ganho-ia/scripts/ganho_ia.py ajustar --sessao <ID> --minutos 150 --tarefa 1
```

A estimativa original fica guardada, para comparar depois o quanto você erra.

## 3. Resumo

```bash
python3 ~/.claude/skills/ganho-ia/scripts/ganho_ia.py resumo --mes 2026-09
python3 ~/.claude/skills/ganho-ia/scripts/ganho_ia.py resumo --dias 7
```

Ao apresentar:

- Separe fato de hipótese.
- Diga quantas sessões ficaram sem estimativa e o tempo delas.
- Se mais da metade do tempo sem IA for só estimado, avise que o número ainda é frágil.
- Não arredonde para cima e não projete o ganho para o ano.

## 4. Sessões pendentes

```bash
python3 ~/.claude/skills/ganho-ia/scripts/ganho_ia.py pendentes --dias 30
```

Mostra o título e o início do pedido, só no terminal. Se não estiver claro o que foi
entregue, pule a sessão e diga isso, em vez de chutar.

## Limites

- O corte de 15 minutos também vale quando a IA trabalha sozinha por muito tempo. O
  tempo medido tende a ficar um pouco abaixo do real.
- O Claude Code apaga históricos antigos. O registro guarda o tempo, mas não o pedido.
