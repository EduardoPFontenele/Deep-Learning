"""
pipeline.py - Pipeline de correcao para um unico aluno.

Formato de entrada do aluno: pasta com 1.cpp, 2.cpp, 3.cpp, etc.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.pdf_extractor import extrair_lista_do_pdf
from core.parser import separar_questoes, separar_solucoes_cpp, carregar_respostas_aluno
from core.compilador import compilar_cpp, formatar_status_compilacao
from core.avaliador_llm import avaliar_questao_com_llm, configurar_cliente
from core.calculador_nota import calcular_nota_final, gerar_feedback_geral
from core.relatorio import gerar_relatorio, salvar_relatorio


def corrigir_aluno(lista_txt: str,gabarito_cpp: str,pasta_aluno: Path,nome_aluno: str,caminho_saida: str,api_key: str,log=None,) -> dict:
    """
    Executa o pipeline completo de correcao para um aluno.

    pasta_aluno deve conter arquivos nomeados 1.cpp, 2.cpp, 3.cpp, etc.
    """
    def _log(msg):
        if log:
            log(msg)
        else:
            print(msg)

    configurar_cliente(api_key)

    _log(f"\n{'='*50}")
    _log(f"  Corrigindo: {nome_aluno}")
    _log(f"{'='*50}")

    questoes  = separar_questoes(lista_txt)
    gabaritos = separar_solucoes_cpp(gabarito_cpp)
    numeros   = [q["numero"] for q in questoes]
    n         = len(questoes)

    _log(f"  {n} questoes na lista.")

    # Carrega os arquivos do aluno (1.cpp, 2.cpp, ...)
    codigo_aluno, respostas = carregar_respostas_aluno(Path(pasta_aluno), numeros)

    presentes = sum(1 for r in respostas if r != "(sem resposta do aluno)")
    _log(f"  {presentes}/{n} arquivo(s) encontrado(s) na pasta do aluno.")

    if len(gabaritos) < n:
        gabaritos += ["(sem gabarito)"] * (n - len(gabaritos))

    # Compilar apenas se houver codigo
    if codigo_aluno.strip():
        _log("  Compilando codigo do aluno...")
        status_comp = compilar_cpp(codigo_aluno)
        _log(f"  {status_comp['mensagem'].splitlines()[0]}")
    else:
        _log("  Nenhum arquivo .cpp encontrado — pulando compilacao.")
        status_comp = {
            "sucesso": False,
            "mensagem": "Nenhum arquivo entregue.",
            "executavel": None,
            "warnings": None,
        }

    status_comp_str = formatar_status_compilacao(status_comp)

    _log(f"  Avaliando {n} questoes com o LLM...\n")
    avaliacoes = []
    for i, questao in enumerate(questoes):
        av = avaliar_questao_com_llm(
            enunciado=questao["enunciado"],
            gabarito=gabaritos[i],
            resposta_aluno=respostas[i],
            status_compilacao=status_comp_str,
            numero_questao=questao["numero"],
            log_callback=_log,
        )
        avaliacoes.append(av)

    resultado = calcular_nota_final(avaliacoes)
    feedback  = gerar_feedback_geral(avaliacoes)

    relatorio = gerar_relatorio(
        avaliacoes=avaliacoes,
        resultado_final=resultado,
        feedback_geral=feedback,
        status_compilacao=status_comp,
        questoes=questoes,
        nome_aluno=nome_aluno,
    )

    salvar_relatorio(relatorio, caminho_saida)
    _log(f"\n  Relatorio salvo em: {caminho_saida}")
    _log(f"  Nota final: {resultado['nota_final']}/100\n")

    return {
        "nome_aluno":      nome_aluno,
        "nota_final":      resultado["nota_final"],
        "media_questoes":  resultado["media_questoes"],
        "relatorio":       relatorio,
        "caminho_saida":   caminho_saida,
    }


def extrair_lista_de_pdf(caminho_pdf: str) -> str:
    return extrair_lista_do_pdf(caminho_pdf)
