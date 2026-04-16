"""
main.py - CLI do Corretor Automatico de C++.

Uso:
  python main.py --lista lista.pdf --gabarito gabarito.cpp \
                 --aluno pasta_do_aluno/ --api-key gsk_...
"""

import sys, argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pipeline import corrigir_aluno, extrair_lista_de_pdf


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--lista",    required=True, help="Lista (.pdf ou .txt)")
    p.add_argument("--gabarito", required=True, help="gabarito.cpp")
    p.add_argument("--aluno",    required=True, help="Pasta do aluno (contem 1.cpp, 2.cpp, ...)")
    p.add_argument("--saida",    default="saida", help="Pasta de saida")
    p.add_argument("--api-key",  default=None)
    return p.parse_args()


def main():
    args = parse_args()
    api_key = args.api_key or __import__("os").environ.get("GROQ_API_KEY", "")
    if not api_key:
        print("ERRO: informe --api-key ou defina GROQ_API_KEY.")
        sys.exit(1)

    lista_path = Path(args.lista)
    lista_txt  = (extrair_lista_de_pdf(str(lista_path))
                  if lista_path.suffix.lower() == ".pdf"
                  else lista_path.read_text(encoding="utf-8"))

    pasta_aluno = Path(args.aluno)
    nome        = pasta_aluno.name
    pasta_saida = Path(args.saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)

    res = corrigir_aluno(
        lista_txt    = lista_txt,
        gabarito_cpp = Path(args.gabarito).read_text(encoding="utf-8"),
        pasta_aluno  = pasta_aluno,
        nome_aluno   = nome,
        caminho_saida= str(pasta_saida / f"relatorio_{nome}.txt"),
        api_key      = api_key,
    )

    print(f"\nNota final: {res['nota_final']}/100")
    print(f"Relatorio: {res['caminho_saida']}")


if __name__ == "__main__":
    main()
