# Corretor Automatico de Listas C++ com LLM

## Instalacao
```bash
pip install groq pdfplumber
```

## Estrutura esperada do aluno

Uma pasta com os arquivos nomeados pelo numero da questao:
```
joao_silva/
├── 1.cpp
├── 2.cpp
├── 3.cpp
└── 5.cpp   <- questao 4 ausente = nota 0 automaticamente
```

## Interface grafica
```bash
python gui.py
```

Passos:
1. Cole a chave API da Groq (https://console.groq.com)
2. Selecione o PDF da lista
3. Selecione o gabarito.cpp
4. Selecione a pasta do aluno (ex: joao_silva/)
5. Clique em Corrigir

## Linha de comando
```bash
python main.py \
  --lista _Prog2__Lista_4___2025_2-2.pdf \
  --gabarito gabarito.cpp \
  --aluno beatriz_lima/ \
  --api-key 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 \
```

## cd C:\Users\jaoza\Downloads\ayla_prog_2\deep\corretor-cpp-final

## Criterios (0-10 por questao)
- Logica (0-4)
- STL / C++ Moderno (0-3)
- Estrutura (0-2)
- Boas Praticas (0-1)
