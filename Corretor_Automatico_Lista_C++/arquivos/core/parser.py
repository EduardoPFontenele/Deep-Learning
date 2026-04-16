import re
from pathlib import Path


def ler_arquivo(caminho: str) -> str:
    try:
        return Path(caminho).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(f"Arquivo nao encontrado: {caminho}")


def separar_questoes(conteudo_lista: str) -> list[dict]:
    """
    Separa a lista de exercicios (formato QUESTAO N) em dicts individuais.
    Retorna: [{"numero": 1, "enunciado": "..."}, ...]
    """
    questoes = []
    blocos = re.split(r'(?=QUESTAO\s+\d+)', conteudo_lista.strip())
    for bloco in blocos:
        bloco = bloco.strip()
        if not bloco:
            continue
        match = re.match(r'QUESTAO\s+(\d+)\s*\n(.*)', bloco, re.DOTALL)
        if match:
            questoes.append({
                "numero": int(match.group(1)),
                "enunciado": match.group(2).strip(),
            })
    return questoes


def separar_solucoes_cpp(conteudo_cpp: str) -> list[str]:
    """
    Separa o gabarito (arquivo unico com marcadores) em blocos por questao.
    Remove o main() do gabarito pois ele so chama as funcoes — nao e relevante
    para comparacao com o codigo do aluno.
    """
    partes = re.split(r'//\s*={10,}\s*QUESTAO\s+\d+\s*={10,}', conteudo_cpp)
    solucoes = []
    for parte in partes[1:]:
        sem_main = re.sub(r'\nint main\(\).*', '', parte, flags=re.DOTALL)
        solucoes.append(sem_main.strip())
    return solucoes


def carregar_respostas_aluno(pasta: Path, numeros_questoes: list[int]) -> tuple[str, list[str]]:
    """
    Carrega os arquivos 1.cpp, 2.cpp, ... de uma pasta de aluno.

    IMPORTANTE: o conteudo completo de cada arquivo (incluindo main) e passado
    ao LLM — nao removemos o main pois para arquivos individuais por questao,
    o main() E a resposta do aluno.

    Retorna:
      codigo_completo  — todos os .cpp concatenados (para compilar)
      respostas        — lista alinhada com numeros_questoes
    """
    respostas = []
    partes_codigo = []

    for n in numeros_questoes:
        arq = pasta / f"{n}.cpp"
        if arq.exists():
            conteudo = arq.read_text(encoding="utf-8")
            partes_codigo.append(conteudo)
            # Passa o arquivo COMPLETO ao LLM (main incluido)
            respostas.append(conteudo.strip())
        else:
            respostas.append("(sem resposta do aluno)")

    codigo_completo = "\n\n".join(partes_codigo)
    return codigo_completo, respostas
