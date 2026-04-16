import re
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    raise ImportError("Instale pdfplumber: pip install pdfplumber")

def extrair_texto_pdf(caminho_pdf: str) -> str:
    """Extrai todo o texto do PDF concatenando todas as páginas."""
    texto = []
    with pdfplumber.open(caminho_pdf) as pdf:
        for pagina in pdf.pages:
            t = pagina.extract_text()
            if t:
                texto.append(t)
    return "\n".join(texto)

_RE_EXERCICIO_HEADER = re.compile(
    r'Exerc(?:´\s*[ií]|[ií])cio\s+(\d+)\s*:.*',
    re.IGNORECASE
)

_RE_QUESTAO_HEADER = re.compile(
    r'(?:Quest[aã]o|QUESTAO)\s+(\d+)',
    re.IGNORECASE
)

def _normalizar_linha(linha: str) -> str:
    linha = re.sub(r'\s{2,}', ' ', linha)
    return linha.strip()


def separar_blocos_exercicios(texto: str) -> list[tuple[int, str]]:
    linhas = texto.splitlines()
    blocos: list[tuple[int, list[str]]] = []   # (numero, [linhas])
    bloco_atual: list[str] | None = None
    numero_atual: int | None = None

    for linha in linhas:
        linha_norm = _normalizar_linha(linha)
        if not linha_norm:
            if bloco_atual is not None:
                bloco_atual.append("")
            continue

        # Verifica se é cabeçalho de exercício
        m = _RE_EXERCICIO_HEADER.match(linha_norm) or _RE_QUESTAO_HEADER.match(linha_norm)
        if m:
            # Salva bloco anterior
            if bloco_atual is not None:
                blocos.append((numero_atual, bloco_atual))

            numero_atual = int(m.group(1))
            bloco_atual = []

            # Adiciona a linha do cabeçalho como título (sem o prefixo "Exercício N:")
            titulo = re.sub(r'^Exerc[ií]cio\s+\d+\s*:\s*', '', linha_norm, flags=re.IGNORECASE)
            titulo = re.sub(r'^(?:Quest[aã]o|QUESTAO)\s+\d+\s*', '', titulo, flags=re.IGNORECASE)
            if titulo.strip():
                bloco_atual.append(titulo.strip())
        else:
            if bloco_atual is not None:
                bloco_atual.append(linha_norm)

    # Último bloco
    if bloco_atual is not None and numero_atual is not None:
        blocos.append((numero_atual, bloco_atual))

    # Limpa linhas vazias no final de cada bloco e monta string
    resultado = []
    for numero, linhas_bloco in blocos:
        texto_bloco = "\n".join(linhas_bloco).strip()

        # Remove linhas que sejam só cabeçalho da universidade/disciplina
        texto_bloco = _remover_cabecalho_institucional(texto_bloco)

        if texto_bloco:
            resultado.append((numero, texto_bloco))

    return resultado


def _remover_cabecalho_institucional(texto: str) -> str:
    padroes_remover = [
        r'^Universidade.*$',
        r'^Bacharelado.*$',
        r'^Programa[çc][aã]o\s+\d.*$',
        r'^Lista\s+\d.*$',
        r'^Semestre.*$',
        r'^Introdu[çc][aã]o.*$',
        r'^Cen[aá]rio:.*$',   # Linha "Cenário:" — mantemos junto ao bloco
    ]
    linhas = texto.splitlines()
    filtradas = []
    for linha in linhas:
        removida = any(re.match(p, linha.strip(), re.IGNORECASE) for p in padroes_remover)
        if not removida:
            filtradas.append(linha)
    return "\n".join(filtradas).strip()

def converter_para_formato_lista(blocos: list[tuple[int, str]]) -> str:
    partes = []
    for numero, enunciado in blocos:
        partes.append(f"QUESTAO {numero}\n{enunciado}")

    return "\n\n".join(partes)

def extrair_lista_do_pdf(caminho_pdf: str) -> str:
    texto_bruto = extrair_texto_pdf(caminho_pdf)
    blocos = separar_blocos_exercicios(texto_bruto)

    if not blocos:
        raise ValueError(
            "Nenhum exercício detectado no PDF.\n"
            "Verifique se o PDF contém padrões como 'Exercício N:' ou 'Questão N'."
        )

    return converter_para_formato_lista(blocos)

def salvar_lista_extraida(caminho_pdf: str, caminho_saida: str) -> str:
    conteudo = extrair_lista_do_pdf(caminho_pdf)
    Path(caminho_saida).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho_saida).write_text(conteudo, encoding="utf-8")
    return conteudo

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python pdf_extractor.py <caminho_pdf>")
        sys.exit(1)
    resultado = extrair_lista_do_pdf(sys.argv[1])
    print(resultado)
