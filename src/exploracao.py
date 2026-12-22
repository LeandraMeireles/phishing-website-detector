#Compara as características de URLs legítimas e de phishing.

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # só salva o gráfico, sem abrir janela
import matplotlib.pyplot as plt
import pandas as pd

from src.features import extrair_caracteristicas

ORIGEM = Path("data/processed/urls_limpas.csv")
TABELA = Path("data/processed/caracteristicas.csv")
RESUMO = Path("reports/resumo_por_classe.csv")
GRAFICO = Path("reports/comparacao_por_classe.png")


def main() -> None:
    dados = pd.read_csv(ORIGEM)
    print("Extraindo características, aguarde...")
    carac = pd.DataFrame([extrair_caracteristicas(u) for u in dados["url"]])

    pd.concat([carac, dados[["phishing", "dominio"]]], axis=1).to_csv(TABELA, index=False)

    medias = carac.groupby(dados["phishing"]).mean().T
    medias = medias.rename(columns={0: "legitima", 1: "phishing"})
    RESUMO.parent.mkdir(parents=True, exist_ok=True)
    medias.to_csv(RESUMO)
    print("\nMédia de cada característica por classe:")
    print(medias.round(3).to_string())

    fig, eixos = plt.subplots(3, 3, figsize=(11, 9))
    for eixo, (nome, linha) in zip(eixos.flat, medias.iterrows()):
        eixo.bar(linha.index, linha.values, color=["tab:blue", "tab:red"])
        eixo.set_title(nome)
    fig.tight_layout()
    fig.savefig(GRAFICO, dpi=120)
    print(f"\nSalvos: {TABELA}, {RESUMO} e {GRAFICO}")


if __name__ == "__main__":
    main()