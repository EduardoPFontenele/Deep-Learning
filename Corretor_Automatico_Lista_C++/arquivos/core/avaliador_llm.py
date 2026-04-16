import os
import json
import re
import time
from pathlib import Path

from groq import Groq, APIConnectionError, RateLimitError, APIStatusError

PROMPT_TEMPLATE_PATH = Path(__file__).parent.parent / "prompt" / "prompt_template.txt"
GROQ_MODEL = "llama-3.1-8b-instant"

_cliente_global: Groq | None = None

def configurar_cliente(api_key: str) -> None:
    global _cliente_global
    _cliente_global = Groq(api_key=api_key)


def _get_cliente() -> Groq:
    global _cliente_global

    if _cliente_global is None:
        chave = os.environ.get("GROQ_API_KEY")
        if not chave:
            raise ValueError("API key da Groq não configurada. Use configurar_cliente() ou defina GROQ_API_KEY.")
        _cliente_global = Groq(api_key=chave)

    return _cliente_global

def carregar_template() -> str:
    return PROMPT_TEMPLATE_PATH.read_text(encoding="utf-8")

def montar_prompt(enunciado: str, gabarito: str, resposta_aluno: str, status_compilacao: str) -> str:
    template = carregar_template()

    return (
        template
        .replace("{enunciado}", enunciado)
        .replace("{gabarito}", gabarito)
        .replace("{resposta_aluno}", resposta_aluno)
        .replace("{status_compilacao}", status_compilacao)
    )


def extrair_json_da_resposta(texto: str) -> dict:
    texto_limpo = re.sub(r'```(?:json)?\s*', '', texto).strip()
    texto_limpo = texto_limpo.replace('```', '').strip()

    match = re.search(r'\{.*\}', texto_limpo, re.DOTALL)
    if match:
        try:
            dados = json.loads(match.group())
            return validar_estrutura_json(dados)
        
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON inválido retornado pelo LLM: {e}\nTexto: {texto_limpo[:300]}")

    raise ValueError(f"Nenhum JSON encontrado na resposta: {texto[:300]}")


def validar_estrutura_json(dados: dict) -> dict:
    def clamp(valor, minv, maxv, padrao):
        try:
            return max(minv, min(maxv, int(valor)))
        except (TypeError, ValueError):
            return padrao

    logica = clamp(dados.get("logica"), 0, 4, 0)
    stl = clamp(dados.get("stl"), 0, 3, 0)
    estrutura = clamp(dados.get("estrutura"), 0, 2, 0)
    boas_praticas = clamp(dados.get("boas_praticas"),  0, 1, 0)
    nota_questao = logica + stl + estrutura + boas_praticas
    feedback = dados.get("feedback", "Sem feedback fornecido.")

    return {
        "logica": logica,
        "stl": stl,
        "estrutura": estrutura,
        "boas_praticas": boas_praticas,
        "nota_questao": nota_questao,
        "feedback": str(feedback),
    }

def avaliar_questao_com_llm(
    enunciado: str,
    gabarito: str,
    resposta_aluno: str,
    status_compilacao: str,
    numero_questao: int,
    max_tentativas: int = 3,
    log_callback=None,
) -> dict:

    prompt = montar_prompt(enunciado, gabarito, resposta_aluno, status_compilacao)

    def log(msg):
        if log_callback:
            log_callback(msg)
        else:
            print(msg)

    log(f"> Avaliando questão {numero_questao} com Groq ({GROQ_MODEL})...")

    for tentativa in range(1, max_tentativas + 1):
        try:
            resposta = _get_cliente().chat.completions.create(
                model=GROQ_MODEL,
                max_tokens=1000,
                temperature=0.2,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Você é um professor especialista em C++ moderno e STL. "
                            "Sempre responda APENAS com um objeto JSON válido, "
                            "sem texto adicional, sem blocos de código markdown."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
            )

            texto_resposta = resposta.choices[0].message.content
            resultado = extrair_json_da_resposta(texto_resposta)
            log(f"> Questão {numero_questao}: {resultado['nota_questao']}/10")
            return resultado

        except RateLimitError:
            espera = 10 * tentativa
            log(f"> Rate limit atingido. Aguardando {espera}s (tentativa {tentativa}/{max_tentativas})...")
            time.sleep(espera)

        except APIConnectionError as e:
            log(f"> Erro de conexão na tentativa {tentativa}/{max_tentativas}: {e}")
            time.sleep(3 * tentativa)

        except (APIStatusError, ValueError) as e:
            log(f"> Erro na tentativa {tentativa}/{max_tentativas}: {e}")
            if tentativa < max_tentativas:
                time.sleep(2 * tentativa)

    log(f"> Falha definitiva na questão {numero_questao}. Atribuindo nota 0.")
    return {
        "logica": 0, "stl": 0, "estrutura": 0, "boas_praticas": 0,
        "nota_questao": 0,
        "feedback": "Erro ao chamar o LLM (Groq). Avaliação não disponível.",
    }
