"""
relatorio.py - Gera o relatorio final de correcao em texto formatado.
Adaptado para criterios: logica, stl, estrutura, boas_praticas.
"""

from datetime import datetime
from pathlib import Path

LINHA = "-" * 60


def barra(valor: float, maximo: float, largura: int = 20) -> str:
    p = valor / maximo if maximo > 0 else 0
    n = int(p * largura)
    return f"[{'#' * n}{'.' * (largura - n)}] {valor:.0f}/{maximo:.0f}"


def formatar_questao(numero: int, av: dict) -> str:
    linhas = [
        f"QUESTAO {numero}",
        LINHA,
        f"  Logica:        {barra(av['logica'], 4)}",
        f"  STL/C++mod:    {barra(av['stl'], 3)}",
        f"  Estrutura:     {barra(av['estrutura'], 2)}",
        f"  Boas praticas: {barra(av['boas_praticas'], 1)}",
        "",
        f"  Nota da questao: {av['nota_questao']}/10",
        "",
        "  Feedback:",
    ]
    for frase in av.get("feedback", "Sem feedback.").split(". "):
        frase = frase.strip()
        if frase:
            linhas.append(f"    {frase}.")
    return "\n".join(linhas)


def gerar_relatorio(avaliacoes, resultado_final, feedback_geral, status_compilacao, questoes, nome_aluno="Aluno") -> str:
    agora = datetime.now().strftime("%d/%m/%Y as %H:%M")

    linhas = [
        "=" * 60,
        f"  CORRETOR AUTOMATICO DE C++ - {nome_aluno.upper()}",
        f"  Gerado em: {agora}",
        "=" * 60,
        "",
        "STATUS DE COMPILACAO",
        LINHA,
    ]

    if status_compilacao["sucesso"]:
        linhas.append("  OK - O codigo compilou com sucesso.")
        if status_compilacao.get("warnings"):
            linhas.append(f"  Avisos:\n{status_compilacao['warnings']}")
    else:
        linhas.append("  FALHOU - O codigo do aluno nao compilou.")
        msg = status_compilacao["mensagem"].replace("Erro de compilacao:\n", "")
        for l in msg.split("\n")[:8]:
            linhas.append(f"    {l}")

    linhas += ["", "=" * 60, "  CORRECAO POR QUESTAO", "=" * 60, ""]

    for i, (av, q) in enumerate(zip(avaliacoes, questoes), start=1):
        linhas.append(formatar_questao(i, av))
        linhas.append("")

    nota_final = resultado_final["nota_final"]
    media = resultado_final["media_questoes"]

    if nota_final >= 90:
        icone = "EXCELENTE"
    elif nota_final >= 70:
        icone = "BOM"
    elif nota_final >= 50:
        icone = "REGULAR"
    else:
        icone = "INSUFICIENTE"

    linhas += [
        "=" * 60,
        "  RESULTADO FINAL",
        "=" * 60,
        "",
        f"  Media das questoes: {media}/10",
        f"  Nota final: {nota_final}/100  [{icone}]",
        "",
        "  Feedback Geral:",
        f"    {feedback_geral}",
        "",
        "=" * 60,
    ]

    return "\n".join(linhas)


def salvar_relatorio(conteudo: str, caminho: str) -> None:
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho).write_text(conteudo, encoding="utf-8")
