"""
compilador.py - Compila o código C++ do aluno e retorna o status.
"""

import subprocess
import tempfile
import os
from pathlib import Path


def compilar_cpp(codigo_cpp: str, timeout: int = 15) -> dict:
    with tempfile.TemporaryDirectory() as tmpdir:
        src_path = os.path.join(tmpdir, "aluno.cpp")
        exe_path = os.path.join(tmpdir, "programa")
        
        # Grava o código no arquivo temporário
        Path(src_path).write_text(codigo_cpp, encoding="utf-8")
        
        try:
            resultado = subprocess.run(
                ["g++", "-std=c++17", "-Wall", "-o", exe_path, src_path],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if resultado.returncode == 0:
                return {
                    "sucesso": True,
                    "mensagem": "✅ Compilação bem-sucedida.",
                    "executavel": exe_path,
                    "warnings": resultado.stderr.strip() if resultado.stderr else None
                }
            else:
                erros = resultado.stderr.strip()
                return {
                    "sucesso": False,
                    "mensagem": f"❌ Erro de compilação:\n{erros}",
                    "executavel": None,
                    "warnings": None
                }
        
        except subprocess.TimeoutExpired:
            return {
                "sucesso": False,
                "mensagem": "⏱️ Timeout: compilação excedeu o tempo limite.",
                "executavel": None,
                "warnings": None
            }
        except FileNotFoundError:
            return {
                "sucesso": False,
                "mensagem": "⚠️ Compilador g++ não encontrado. Instale o build-essential.",
                "executavel": None,
                "warnings": None
            }


def verificar_compilador() -> bool:
    """Verifica se g++ está disponível no sistema."""
    try:
        subprocess.run(["g++", "--version"], capture_output=True, timeout=5)
        return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def formatar_status_compilacao(resultado: dict) -> str:
    """Formata o resultado da compilação para inclusão no prompt."""
    if resultado["sucesso"]:
        status = "COMPILAÇÃO: OK\n"
        if resultado.get("warnings"):
            status += f"Avisos do compilador:\n{resultado['warnings']}"
    else:
        status = f"COMPILAÇÃO: FALHOU\n{resultado['mensagem']}"
    return status
