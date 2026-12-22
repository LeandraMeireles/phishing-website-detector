"""Mostra recall e falsos positivos para cada limite, na validação.

Rode na pasta principal do projeto: python -m src.limiar
"""
import joblib

from src.treino import MODELO, carregar, carregar_tranco, dividir


def main() -> None:
    df = carregar()
    # mesma divisão do treino (mesma semente)
    resto, _ = dividir(df, 0.20)
    _, validacao = dividir(resto, 0.25)

    salvo = joblib.load(MODELO)
    prob = salvo["modelo"].predict_proba(validacao[salvo["colunas"]])[:, 1]
    phishing = validacao["phishing"].to_numpy() == 1
    tranco_val, _ = carregar_tranco(set(df["dominio"]))
    prob_tranco = salvo["modelo"].predict_proba(tranco_val[salvo["colunas"]])[:, 1]

    print("limite  recall  fp_phiusiil  fp_tranco")
    for limite in (10, 20, 30, 40, 50, 60, 70):
        alerta = prob >= limite / 100
        fp_tranco = (prob_tranco >= limite / 100).mean()
        print(
            f"{limite:>6}  {alerta[phishing].mean():.3f}   "
            f"{alerta[~phishing].mean():.3f}        {fp_tranco:.3f}"
        )


if __name__ == "__main__":
    main()