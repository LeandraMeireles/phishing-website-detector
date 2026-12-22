"""Limpa o PhiUSIIL e salva o resultado em data/processed/.

Rode na pasta principal do projeto: py -m src.limpeza
"""
from pathlib import Path

import pandas as pd

from src.features import URLInvalida, dominio_registrado

ORIGEM = Path("data/raw/PhiUSIIL_Phishing_URL_Dataset.csv")
DESTINO = Path("data/processed/urls_limpas.csv")


def _dominio_ou_nada(url: str):
    try:
        return dominio_registrado(url)
    except URLInvalida:
        return None


def limpar(dados: pd.DataFrame) -> pd.DataFrame:
    df = dados[["URL", "label"]].dropna().copy()
    df.columns = ["url", "label"]
    df["url"] = df["url"].astype(str).str.strip()

    # no original 0 = phishing; aqui passa a ser 1 = phishing
    df["phishing"] = (df.pop("label") == 0).astype(int)

    # a mesma URL com as duas classes não é confiável: sai por completo
    conflito = df.groupby("url")["phishing"].transform("nunique") > 1
    df = df[~conflito].drop_duplicates(subset="url")

    df = df.assign(dominio=df["url"].map(_dominio_ou_nada))
    return df.dropna(subset=["dominio"]).reset_index(drop=True)


def main() -> None:
    dados = pd.read_csv(ORIGEM)
    limpos = limpar(dados)

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    limpos.to_csv(DESTINO, index=False)

    print(f"Linhas antes: {len(dados)}")
    print(f"Linhas depois: {len(limpos)}")
    print(limpos["phishing"].value_counts())
    print(f"Domínios diferentes: {limpos['dominio'].nunique()}")
    print(f"Salvo em {DESTINO}")


if __name__ == "__main__":
    main()