# Corretor Automático de Listas de C++ com LLM

Ferramenta que corrige listas de exercícios de C++ de forma automática, combinando **compilação real** do código do aluno com **avaliação por um modelo de linguagem** (Llama 3.1 via API da Groq). Para cada questão, o sistema gera uma nota por rubrica e um feedback em texto; ao final, monta um relatório individual do aluno.

O objetivo é reduzir o tempo de correção de listas em disciplinas de programação sem abrir mão de um critério consistente e explicável para cada nota.

## Como funciona

```
 lista.pdf ──► extração de texto ──► separa as questões ──┐
 gabarito.cpp ──► separa as soluções de referência ────────┤
                                                           ▼
 pasta do aluno (1.cpp, 2.cpp, ...) ──► compila com g++ ──► monta o prompt ──► LLM (Groq)
                                                                                  │
                                         relatório .txt ◄── calcula a nota ◄── JSON validado
```

1. **Extração da lista** (`core/pdf_extractor.py`): lê o PDF com `pdfplumber` e recupera o enunciado de cada questão.
2. **Separação** (`core/parser.py`): divide enunciados, soluções do gabarito e respostas do aluno por número de questão. Questão sem arquivo recebe nota zero automaticamente.
3. **Compilação** (`core/compilador.py`): compila cada resposta com `g++ -std=c++17 -Wall` em diretório temporário e com timeout. O resultado (sucesso, avisos ou erros) entra no prompt.
4. **Avaliação com LLM** (`core/avaliador_llm.py` + `prompt/prompt_template.txt`): envia enunciado, gabarito, código do aluno e status de compilação. O prompt define a rubrica, regras de julgamento (o que aceitar e o que penalizar) e exige resposta **somente em JSON**.
5. **Validação e robustez**: o JSON é extraído do texto e validado (cada critério é limitado à sua faixa de pontos). Falhas de conexão, limite de requisições ou respostas inválidas disparam novas tentativas com espera progressiva.
6. **Nota e relatório** (`core/calculador_nota.py`, `core/relatorio.py`): calcula a média das questões, gera um feedback geral com pontos fortes e pontos a melhorar e salva o relatório.

## Rubrica (0 a 10 por questão)

| Critério | Pontos | O que avalia |
|---|---|---|
| Lógica | 0–4 | Todos os passos do enunciado implementados corretamente |
| STL / C++ moderno | 0–3 | Uso dos recursos pedidos (`constexpr`, `std::array`, `std::vector`, `.at()`, range-based for, algoritmos STL) |
| Estrutura | 0–2 | Organização e legibilidade |
| Boas práticas | 0–1 | Nomes descritivos, variáveis inicializadas, sem *magic numbers* |

A nota final do aluno vai de 0 a 100 (média das questões × 10).

## Tecnologias

Python 3.12 · API da Groq (`llama-3.1-8b-instant`) · pdfplumber · g++ · Tkinter (interface gráfica)

## Como executar

Pré-requisitos: Python 3.12+, `g++` no PATH e uma chave de API da Groq (gratuita em https://console.groq.com).

```bash
pip install groq pdfplumber
export GROQ_API_KEY="sua-chave-aqui"   # no Windows (PowerShell): $env:GROQ_API_KEY="sua-chave-aqui"
```

**Interface gráfica**

```bash
python gui.py
```

Informe a chave da API, o PDF da lista, o `gabarito.cpp` e a pasta do aluno, e clique em **Corrigir**.

**Linha de comando**

```bash
python main.py \
  --lista "../PARA TESTAR O PROGRAMA/_Prog2__Lista_4___2025_2-2.pdf" \
  --gabarito "../PARA TESTAR O PROGRAMA/gabarito.cpp" \
  --aluno "../PARA TESTAR O PROGRAMA/alunos/fernanda_dias/" \
  --saida saida
```

> Nunca coloque a chave da API no código ou no README. Use a variável de ambiente `GROQ_API_KEY`.

## Estrutura esperada da pasta do aluno

Um arquivo `.cpp` por questão, nomeado pelo número:

```
fernanda_dias/
├── 1.cpp
├── 2.cpp
├── 3.cpp
└── 5.cpp   <- questão 4 ausente = nota 0 automaticamente
```

A pasta `PARA TESTAR O PROGRAMA/` traz uma lista real, o gabarito e entregas de alunos fictícios para testar a ferramenta.

## Estrutura do projeto

```
arquivos/
├── main.py              # interface de linha de comando
├── gui.py               # interface gráfica (Tkinter)
├── pipeline.py          # orquestra a correção de um aluno
├── prompt/
│   └── prompt_template.txt
└── core/
    ├── pdf_extractor.py
    ├── parser.py
    ├── compilador.py
    ├── avaliador_llm.py
    ├── calculador_nota.py
    └── relatorio.py
```

O arquivo `Relatório_e_Guia_de_Uso.pdf` (na pasta acima) traz o relatório completo do projeto.
