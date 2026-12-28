# Skills para o Claude

Quatro skills que criei para o meu dia a dia. Uma skill é um conjunto de instruções que
ensina o Claude a fazer uma tarefa sempre do mesmo jeito.

*Four Claude skills I created for my own work. The instructions are in Portuguese, and Claude
can follow them in any language.*

| Skill | O que faz | What it does |
|---|---|---|
| [`ganho-ia`](ganho-ia/SKILL.md) | Mede quanto tempo cada tarefa levou com IA e estima quanto levaria sem ela | Compares how long a task took with AI and without it |
| [`mapa-mental-dinamico`](mapa-mental-dinamico/SKILL.md) | Cria um mapa mental em uma página, que se revela a cada tecla | Builds a mind map that opens one key at a time |
| [`revisor-pr`](revisor-pr/SKILL.md) | Revisa uma mudança de código em seis quesitos e diz se pode ou não enviar | Reviews a code change and says if it can be sent |
| [`arquivista`](arquivista/SKILL.md) | Desenha com você o mapa das pastas, decide onde cada arquivo fica e nunca apaga nada | Draws your folder map with you and finds a place for each file |

## Como usar

No Claude Code, copie a pasta da skill para `~/.claude/skills/` e abra uma nova sessão:

```bash
git clone https://github.com/Amandadsbs/skills-claude.git
mkdir -p ~/.claude/skills
cp -R skills-claude/arquivista ~/.claude/skills/
```

Troque `arquivista` pela skill que quiser. A `ganho-ia` pede um passo a mais, explicado no
`SKILL.md` dela, e funciona em macOS e Linux.

Criadas por [Amanda Dias](https://amanda-dias.vercel.app).
