"""Testa o modelo salvo com dados de fora do PhiUSIIL.
"""
from pathlib import Path

import joblib
import pandas as pd

from src.features import URLInvalida, extrair_caracteristicas, host_normalizado
from src.treino import MODELO, SEMENTE, URLS

TRANCO = Path("data/raw/tranco.csv")
RESULTADO = Path("reports/teste_externo.csv")
AMOSTRA_TRANCO = 10_000
LIMITES = (30, 50, 70)


def montar(urls, vistos: set) -> pd.DataFrame:
    """Uma linha por host válido que não aparece no PhiUSIIL."""
    hosts = {}
    invalidas = 0
    for url in urls:
        try:
            hosts.setdefault(host_normalizado(url), url)
        except URLInvalida:
            invalidas += 1
    novos = {h: u for h, u in hosts.items() if h not in vistos}
    print(f"  {len(urls)} linhas, {invalidas} inválidas, {len(hosts)} hosts diferentes,")
    print(f"  {len(hosts) - len(novos)} já presentes no PhiUSIIL, {len(novos)} usados")
    return pd.DataFrame(
        [{**extrair_caracteristicas(u), "host": h} for h, u in novos.items()]
    )


def main() -> None:
    if not TRANCO.exists():
        raise SystemExit(f"Falta o arquivo {TRANCO}")

    salvo = joblib.load(MODELO)
    vistos = set(pd.read_csv(URLS)["url"].map(host_normalizado))

    tranco = pd.read_csv(TRANCO, header=None, names=["posicao", "dominio"])
    tranco = tranco.sample(min(AMOSTRA_TRANCO, len(tranco)), random_state=SEMENTE)

    linhas = []
    nome = "tranco (alerta = falso positivo)"
    print(f"\n{nome}")
    dados = montar(list(tranco["dominio"].astype(str)), vistos)
    if dados.empty:
        print("  nada para avaliar")
    else:
        prob = salvo["modelo"].predict_proba(dados[salvo["colunas"]])[:, 1]
        for limite in LIMITES:
            taxa = (prob >= limite / 100).mean()
            print(f"  pontuação {limite} ou mais: {taxa:.1%}")
            linhas.append(
                {"grupo": nome, "hosts": len(dados), "limite": limite, "com_alerta": taxa}
            )

    RESULTADO.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(linhas).to_csv(RESULTADO, index=False)
    print(f"\nResumo salvo em {RESULTADO}")


if __name__ == "__main__":
    main()