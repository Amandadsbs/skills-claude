#!/usr/bin/env python3
"""
ganho_ia.py

Registra, por sessao do Claude Code, o tempo ativo gasto com a IA e a estimativa
de quanto a mesma tarefa levaria sem ela. Alimenta a skill `ganho-ia`.

O tempo ativo sai do transcript da sessao: soma dos intervalos entre registros
consecutivos, descartando o intervalo acima de PAUSA_MAX_MIN. Assim, sessao
esquecida aberta nao infla o numero.

A estimativa manual e sempre hipotese ate a pessoa confirmar ou ajustar. O
resumo separa as duas coisas.

Privacidade: nao grava texto de mensagem nem caminho completo. Do caminho fica so
a primeira pasta, porque a subpasta costuma ter nome de cliente. O registro fica
em ~/.claude/ganho-ia/registro.json, e a variavel GANHO_IA_REGISTRO muda o lugar.

Funciona em macOS e Linux.

Uso:
  ganho_ia.py registrar                   hook SessionEnd, le o JSON do stdin
  ganho_ia.py contexto                    hook SessionStart, informa o ID da sessao
  ganho_ia.py sincronizar                 relê todos os transcripts
  ganho_ia.py estimar --sessao ID --atividade TXT --tipo TIPO --minutos N --justificativa TXT
  ganho_ia.py ajustar --sessao ID --minutos N [--tarefa K] [--justificativa TXT]
  ganho_ia.py pendentes [--dias N]
  ganho_ia.py resumo [--mes AAAA-MM | --de AAAA-MM-DD --ate AAAA-MM-DD | --dias N]
"""

import argparse
import fcntl
import glob
import json
import os
import re
import sys
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
PROJETOS_CLAUDE = HOME / ".claude" / "projects"
REGISTRO = Path(os.environ.get(
    "GANHO_IA_REGISTRO",
    HOME / ".claude/ganho-ia/registro.json",
))
PAUSA_MAX_MIN = 15
FUSO = datetime.now().astimezone().tzinfo

TIPOS = [
    "documento", "planilha", "analise", "produto-design", "codigo-automacao",
    "conteudo-marketing", "organizacao", "pesquisa", "outro",
]

# CPF, CNPJ e valor em reais nao entram na descricao da atividade.
PADRAO_SENSIVEL = re.compile(
    r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}|\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}|R\$\s*\d"
)


# ---------------------------------------------------------------- registro

@contextmanager
def registro_travado():
    """Abre o registro com trava, porque duas sessoes podem encerrar juntas."""
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    trava = open(REGISTRO.with_suffix(".lock"), "w")
    fcntl.flock(trava, fcntl.LOCK_EX)
    try:
        dados = json.loads(REGISTRO.read_text()) if REGISTRO.exists() else {}
        dados.setdefault("sessoes", {})
        yield dados
        tmp = REGISTRO.with_suffix(".tmp")
        tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1, sort_keys=True))
        tmp.replace(REGISTRO)
    finally:
        fcntl.flock(trava, fcntl.LOCK_UN)
        trava.close()


def ler_registro():
    if not REGISTRO.exists():
        return {"sessoes": {}}
    return json.loads(REGISTRO.read_text())


# ---------------------------------------------------------------- transcript

def local_anonimo(cwd):
    """Guarda so a primeira pasta do caminho, sem subpasta com nome de cliente."""
    if not cwd:
        return "desconhecido"
    try:
        partes = Path(cwd).relative_to(HOME).parts
    except ValueError:
        return "fora-da-pasta-pessoal"
    return partes[0] if partes else "pasta-pessoal"


def ler_transcript(caminho):
    """Devolve inicio, fim, minutos ativos, local e contagem de mensagens."""
    horarios, cwd, msgs_usuario, sessao = [], None, 0, None
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            try:
                d = json.loads(linha)
            except json.JSONDecodeError:
                continue
            sessao = sessao or d.get("sessionId")
            if d.get("isSidechain"):
                continue
            ts = d.get("timestamp")
            if ts:
                try:
                    horarios.append(datetime.fromisoformat(ts.replace("Z", "+00:00")))
                except ValueError:
                    pass
            cwd = cwd or d.get("cwd")
            if d.get("type") == "user" and isinstance(d.get("message", {}).get("content"), str):
                msgs_usuario += 1
    if not horarios:
        return None
    horarios.sort()
    ativo = timedelta()
    for a, b in zip(horarios, horarios[1:]):
        intervalo = b - a
        if intervalo <= timedelta(minutes=PAUSA_MAX_MIN):
            ativo += intervalo
    return {
        "sessao": sessao or Path(caminho).stem,
        "inicio": horarios[0].astimezone(FUSO).isoformat(timespec="minutes"),
        "fim": horarios[-1].astimezone(FUSO).isoformat(timespec="minutes"),
        "minutos_ativos": round(ativo.total_seconds() / 60, 1),
        "local": local_anonimo(cwd),
        "mensagens_usuario": msgs_usuario,
    }


def titulo_e_pedido(caminho):
    """So para exibir no terminal ao estimar pendentes. Nunca vai para o registro."""
    titulo, pedido = None, None
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            try:
                d = json.loads(linha)
            except json.JSONDecodeError:
                continue
            if d.get("type") == "ai-title":
                titulo = d.get("aiTitle")
            conteudo = d.get("message", {}).get("content") if d.get("type") == "user" else None
            if pedido is None and isinstance(conteudo, str) and not conteudo.startswith("<"):
                pedido = " ".join(conteudo.split())[:300]
    return titulo, pedido


def atualizar_sessao(dados, caminho):
    info = ler_transcript(caminho)
    if not info:
        return None
    s = dados["sessoes"].setdefault(info["sessao"], {"tarefas": []})
    s.update({k: v for k, v in info.items() if k != "sessao"})
    return info["sessao"]


def achar_transcript(sessao):
    achados = glob.glob(str(PROJETOS_CLAUDE / "*" / f"{sessao}.jsonl"))
    return achados[0] if achados else None


# ---------------------------------------------------------------- comandos

def cmd_registrar(_):
    """Hook SessionEnd. Nunca pode quebrar a saida da sessao."""
    try:
        evento = json.load(sys.stdin)
        caminho = evento.get("transcript_path") or achar_transcript(evento.get("session_id", ""))
        if caminho and os.path.exists(caminho):
            with registro_travado() as dados:
                atualizar_sessao(dados, caminho)
    except Exception as e:  # noqa: BLE001
        print(f"ganho-ia: registro falhou, {e}", file=sys.stderr)


def cmd_contexto(_):
    """Hook SessionStart. O texto impresso entra no contexto do Claude."""
    try:
        sessao = json.load(sys.stdin).get("session_id")
    except Exception:  # noqa: BLE001
        return
    if sessao:
        print(f"ganho-ia: o ID desta sessao e {sessao}. Ao concluir uma tarefa "
              "nao trivial, registre a estimativa de tempo manual com a skill ganho-ia.")


def cmd_sincronizar(_):
    with registro_travado() as dados:
        n = sum(1 for c in glob.glob(str(PROJETOS_CLAUDE / "*" / "*.jsonl"))
                if atualizar_sessao(dados, c))
    print(f"{n} sessoes sincronizadas em {REGISTRO}")


def cmd_estimar(a):
    for campo in (a.atividade, a.justificativa):
        if PADRAO_SENSIVEL.search(campo):
            sys.exit("Recusado: a descricao parece ter CPF, CNPJ ou valor. Use termo generico.")
    if a.minutos <= 0:
        sys.exit("Recusado: minutos precisa ser maior que zero.")
    with registro_travado() as dados:
        if a.sessao not in dados["sessoes"]:
            caminho = achar_transcript(a.sessao)
            if not caminho:
                sys.exit(f"Sessao {a.sessao} nao encontrada.")
            atualizar_sessao(dados, caminho)
        tarefas = dados["sessoes"][a.sessao].setdefault("tarefas", [])
        nova = {
            "atividade": a.atividade, "tipo": a.tipo, "minutos_manual": a.minutos,
            "justificativa": a.justificativa, "origem": "estimativa-claude",
            "registrado_em": datetime.now(FUSO).isoformat(timespec="minutes"),
        }
        # Mesma atividade registrada de novo substitui, para nao contar duas vezes.
        for i, t in enumerate(tarefas):
            if t["atividade"] == a.atividade:
                tarefas[i] = nova
                break
        else:
            tarefas.append(nova)
        s = dados["sessoes"][a.sessao]
    print(f"Estimativa registrada: {a.atividade}, {a.minutos} min sem IA, "
          f"{s.get('minutos_ativos', 0)} min ativos na sessao ate agora.")


def cmd_ajustar(a):
    with registro_travado() as dados:
        s = dados["sessoes"].get(a.sessao)
        if not s or not s.get("tarefas"):
            sys.exit("Sessao sem tarefa registrada. Use estimar primeiro.")
        if not 1 <= a.tarefa <= len(s["tarefas"]):
            sys.exit(f"Tarefa {a.tarefa} nao existe. A sessao tem {len(s['tarefas'])}.")
        t = s["tarefas"][a.tarefa - 1]
        t["minutos_estimados_claude"] = t.get("minutos_estimados_claude", t["minutos_manual"])
        t["minutos_manual"] = a.minutos
        t["origem"] = "confirmado"
        if a.justificativa:
            if PADRAO_SENSIVEL.search(a.justificativa):
                sys.exit("Recusado: a justificativa parece ter CPF, CNPJ ou valor.")
            t["justificativa"] = a.justificativa
    print(f"Ajustado: {t['atividade']}, {a.minutos} min sem IA, confirmado.")


def filtrar(sessoes, a):
    hoje = datetime.now(FUSO).date()
    if getattr(a, "mes", None):
        de = datetime.strptime(a.mes + "-01", "%Y-%m-%d").date()
        ate = (de.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    elif getattr(a, "de", None):
        de = datetime.strptime(a.de, "%Y-%m-%d").date()
        ate = datetime.strptime(a.ate, "%Y-%m-%d").date() if a.ate else hoje
    else:
        de, ate = hoje - timedelta(days=(a.dias or 30) - 1), hoje
    for sid, s in sessoes.items():
        dia = datetime.fromisoformat(s["inicio"]).date()
        if de <= dia <= ate:
            yield sid, s
    filtrar.periodo = (de, ate)


def cmd_pendentes(a):
    dados = ler_registro()
    achou = False
    for sid, s in sorted(filtrar(dados["sessoes"], a), key=lambda x: x[1]["inicio"]):
        if s.get("tarefas") or s.get("minutos_ativos", 0) < 1:
            continue
        achou = True
        caminho = achar_transcript(sid)
        titulo, pedido = titulo_e_pedido(caminho) if caminho else (None, None)
        print(f"\n{sid}\n  {s['inicio'][:16]}  {s['minutos_ativos']} min ativos  {s['local']}")
        print(f"  titulo: {titulo or 'sem titulo'}")
        print(f"  pedido: {pedido or 'nao encontrado'}")
    if not achou:
        print("Nenhuma sessao pendente de estimativa no periodo.")


def horas(minutos):
    h, m = divmod(round(minutos), 60)
    return f"{h}h{m:02d}"


def cmd_resumo(a):
    # Atualiza antes, para pegar sessao encerrada sem o hook.
    cmd_sincronizar_silencioso()
    dados = ler_registro()
    sel = list(filtrar(dados["sessoes"], a))
    de, ate = filtrar.periodo
    com = [s for _, s in sel if s.get("tarefas")]
    sem = [s for _, s in sel if not s.get("tarefas") and s.get("minutos_ativos", 0) >= 1]

    ativo_com = sum(s["minutos_ativos"] for s in com)
    manual_conf = sum(t["minutos_manual"] for s in com for t in s["tarefas"]
                      if t["origem"] == "confirmado")
    manual_est = sum(t["minutos_manual"] for s in com for t in s["tarefas"]
                     if t["origem"] != "confirmado")
    manual = manual_conf + manual_est

    print(f"Ganho com IA de {de:%d/%m/%Y} a {ate:%d/%m/%Y}\n")
    print(f"Sessoes com estimativa: {len(com)}")
    print(f"  Tempo com IA, medido:        {horas(ativo_com)}")
    print(f"  Tempo sem IA, total:         {horas(manual)}")
    print(f"    confirmado por voce:       {horas(manual_conf)}")
    print(f"    so estimado pelo Claude:   {horas(manual_est)}")
    if ativo_com:
        print(f"  Tempo poupado:               {horas(manual - ativo_com)}")
        print(f"  Fator:                       {manual / ativo_com:.1f}x mais rapido com IA")
    print(f"\nSessoes sem estimativa: {len(sem)}, com {horas(sum(s['minutos_ativos'] for s in sem))} "
          "de tempo ativo fora da conta acima.")

    por_tipo = defaultdict(lambda: [0.0, 0.0, 0])
    for s in com:
        total_manual = sum(t["minutos_manual"] for t in s["tarefas"]) or 1
        for t in s["tarefas"]:
            # Tempo ativo da sessao repartido na proporcao do tempo manual de cada tarefa.
            por_tipo[t["tipo"]][0] += s["minutos_ativos"] * t["minutos_manual"] / total_manual
            por_tipo[t["tipo"]][1] += t["minutos_manual"]
            por_tipo[t["tipo"]][2] += 1
    if por_tipo:
        print("\nPor tipo de atividade:")
        print(f"  {'tipo':<24}{'tarefas':>8}{'com IA':>10}{'sem IA':>10}{'fator':>8}")
        for tipo, (ia, man, n) in sorted(por_tipo.items(), key=lambda x: -x[1][1]):
            fator = f"{man / ia:.1f}x" if ia else "-"
            print(f"  {tipo:<24}{n:>8}{horas(ia):>10}{horas(man):>10}{fator:>8}")


def cmd_sincronizar_silencioso():
    try:
        with registro_travado() as dados:
            for c in glob.glob(str(PROJETOS_CLAUDE / "*" / "*.jsonl")):
                atualizar_sessao(dados, c)
    except Exception as e:  # noqa: BLE001
        print(f"Aviso: sincronizacao falhou, {e}", file=sys.stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("registrar").set_defaults(f=cmd_registrar)
    sub.add_parser("contexto").set_defaults(f=cmd_contexto)
    sub.add_parser("sincronizar").set_defaults(f=cmd_sincronizar)

    e = sub.add_parser("estimar")
    e.add_argument("--sessao", required=True)
    e.add_argument("--atividade", required=True)
    e.add_argument("--tipo", required=True, choices=TIPOS)
    e.add_argument("--minutos", required=True, type=float)
    e.add_argument("--justificativa", required=True)
    e.set_defaults(f=cmd_estimar)

    j = sub.add_parser("ajustar")
    j.add_argument("--sessao", required=True)
    j.add_argument("--minutos", required=True, type=float)
    j.add_argument("--tarefa", type=int, default=1)
    j.add_argument("--justificativa")
    j.set_defaults(f=cmd_ajustar)

    for nome, f in (("pendentes", cmd_pendentes), ("resumo", cmd_resumo)):
        r = sub.add_parser(nome)
        r.add_argument("--mes")
        r.add_argument("--de")
        r.add_argument("--ate")
        r.add_argument("--dias", type=int)
        r.set_defaults(f=f)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
