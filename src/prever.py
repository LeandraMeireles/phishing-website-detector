"""Pontua uma URL com o modelo salvo. Nada aqui acessa a rede."""
from pathlib import Path

import joblib
import pandas as pd

from src.features import extrair_caracteristicas, host_normalizado

MODELO = Path(__file__).resolve().parents[1] / "models" / "modelo.joblib"

NOMES = {
    "tamanho_host": "Tamanho do host",
    "qtd_pontos": "Quantidade de pontos",
    "qtd_hifens": "Quantidade de hífens",
    "qtd_digitos": "Quantidade de dígitos",
    "proporcao_digitos": "Proporção de dígitos",
    "qtd_subdominios": "Quantidade de subdomínios",
    "tamanho_sufixo": "Tamanho do sufixo (como .com)",
    "eh_ip": "Usa um número IP no lugar do nome",
    "tem_punycode_ou_unicode": "Tem caracteres especiais (Unicode)",
    "entropia_host": "Variedade de caracteres",
    "maior_rotulo": "Maior trecho entre pontos",
    "qtd_palavras_suspeitas": "Palavras como login ou secure",
    "hospedagem_compartilhada": "Hospedagem aberta a qualquer pessoa",
}


def carregar_modelo(caminho: Path = MODELO) -> dict:
    return joblib.load(caminho)


def faixa(pontuacao: int) -> str:
    if pontuacao < 30:
        return "Baixo risco"
    if pontuacao < 70:
        return "Suspeito"
    return "Possível phishing"


def explicar(modelo, x: pd.DataFrame):
    """Peso de cada parte no modelo linear, em relação à média do treino.

    Devolve (sinais, trechos) que aumentaram o risco. Outros tipos de modelo
    não têm essa conta, e as listas voltam vazias.
    """
    passos = getattr(modelo, "named_steps", {})
    if not {"columntransformer", "logisticregression"} <= passos.keys():
        return [], []
    colunas = passos["columntransformer"]
    valores = colunas.transform(x)
    pesos = passos["logisticregression"].coef_[0]
    parcelas = valores.multiply(pesos) if hasattr(valores, "multiply") else valores * pesos
    parcelas = parcelas.toarray()[0] if hasattr(parcelas, "toarray") else parcelas[0]

    numericas = next(c for nome, _, c in colunas.transformers_ if nome == "numeros")
    sinais = [
        (NOMES.get(c, c), x[c].iloc[0], peso)
        for c, peso in zip(numericas, parcelas[colunas.output_indices_["numeros"]])
        # não mostra como motivo algo que o host não tem
        if peso > 0 and x[c].iloc[0] != 0
    ]
    letras = colunas.named_transformers_["texto"].get_feature_names_out()
    trechos = [
        (t, p) for t, p in zip(letras, parcelas[colunas.output_indices_["texto"]]) if p > 0
    ]
    return (
        sorted(sinais, key=lambda s: -s[2])[:4],
        [t for t, _ in sorted(trechos, key=lambda s: -s[1])[:5]],
    )


def analisar(url: str, salvo: dict) -> dict:
    """Levanta URLInvalida, com mensagem pronta, se a URL não servir."""
    host = host_normalizado(url)
    x = pd.DataFrame([{**extrair_caracteristicas(url), "host": host}])[salvo["colunas"]]
    # arredonda para baixo: 70 só aparece se o modelo chegou mesmo a 0,70
    pontuacao = int(salvo["modelo"].predict_proba(x)[0, 1] * 100)
    sinais, trechos = explicar(salvo["modelo"], x)
    return {
        "host": host,
        "pontuacao": pontuacao,
        "faixa": faixa(pontuacao),
        "sinais": sinais,
        "trechos": trechos,
    }