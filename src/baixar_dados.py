"""Baixa o PhiUSIIL (UCI 967) e salva o original em data/raw/."""
from pathlib import Path

from ucimlrepo import fetch_ucirepo

DESTINO = Path("data/raw/PhiUSIIL_Phishing_URL_Dataset.csv")


def main() -> None:
    if DESTINO.exists():
        print(f"O arquivo já existe: {DESTINO}")
        return

    dados = fetch_ucirepo(id=967).data.original
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    dados.to_csv(DESTINO, index=False)

    print(f"Salvo em {DESTINO}")
    print(f"Linhas e colunas: {dados.shape}")
    # nesta base: 1 = legítima, 0 = phishing
    print(dados["label"].value_counts())
    print("Tem a coluna URL:", "URL" in dados.columns)


if __name__ == "__main__":
    main()