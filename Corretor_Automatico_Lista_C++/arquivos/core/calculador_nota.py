def calcular_nota_final(avaliacoes: list[dict]) -> dict:
    if not avaliacoes:
        return {"media_questoes": 0.0, "nota_final": 0, "detalhes": []}

    soma = sum(av["nota_questao"] for av in avaliacoes)
    media = soma / len(avaliacoes)
    nota_final = round(media * 10)

    return {
        "media_questoes": round(media, 2),
        "nota_final": nota_final,
        "detalhes": avaliacoes
    }


def gerar_feedback_geral(avaliacoes: list[dict]) -> str:
    if not avaliacoes:
        return "Sem avaliacoes."

    total = len(avaliacoes)
    media_logica = sum(a["logica"]        for a in avaliacoes) / total
    media_stl    = sum(a["stl"]           for a in avaliacoes) / total
    media_est    = sum(a["estrutura"]     for a in avaliacoes) / total
    media_bp     = sum(a["boas_praticas"] for a in avaliacoes) / total

    problemas = []
    pontos_fortes = []

    if media_logica < 2.0:
        problemas.append("logica dos algoritmos (media abaixo de 2/4)")
    if media_stl < 1.5:
        problemas.append("uso de STL e C++ moderno (media abaixo de 1.5/3)")
    if media_est < 1.0:
        problemas.append("organizacao e estrutura do codigo (media abaixo de 1/2)")
    if media_bp < 0.5:
        problemas.append("boas praticas de programacao (media abaixo de 0.5/1)")

    if media_logica >= 3.0:
        pontos_fortes.append("boa logica de programacao")
    if media_stl >= 2.5:
        pontos_fortes.append("bom dominio de STL e C++ moderno")
    if media_est >= 1.5:
        pontos_fortes.append("boa organizacao de codigo")
    if media_bp >= 0.8:
        pontos_fortes.append("boas praticas bem aplicadas")

    partes = []
    if pontos_fortes:
        partes.append(f"Pontos positivos: {', '.join(pontos_fortes)}.")
    if problemas:
        partes.append(f"Areas para melhoria: {', '.join(problemas)}.")

    nota_media = sum(a["nota_questao"] for a in avaliacoes) / total
    if nota_media < 5:
        partes.append("Recomendacao: Revise std::array, std::vector, constexpr e range-based for.")
    elif nota_media < 7:
        partes.append("Recomendacao: Bom progresso! Foque no uso correto de .at(), begin()/end() e passagem por referencia.")
    else:
        partes.append("Otimo desempenho! Continue explorando algoritmos STL como std::sort, std::find e std::transform.")

    return " ".join(partes) if partes else "Avaliacao concluida."
