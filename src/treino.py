"""Treina e compara cinco algoritmos.

Rode na pasta principal do projeto: python -m src.treino
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.features import (
    URLInvalida, dominio_registrado, extrair_caracteristicas, host_normalizado,
)

ORIGEM = Path("data/processed/caracteristicas.csv")
URLS = Path("data/processed/urls_limpas.csv")
MODELO = Path("models/modelo.joblib")
METRICAS = Path("reports/comparacao_modelos.csv")
SEMENTE = 42
TRANCO = Path("data/raw/tranco.csv")
TESTE_TRANCO = 10_000      # reservados para src.teste_externo
VALIDACAO_TRANCO = 10_000
TREINO_TRANCO = 60_000


def carregar() -> pd.DataFrame:
    """Características mais o texto do host (mesma ordem de linhas)."""
    df = pd.read_csv(ORIGEM)
    urls = pd.read_csv(URLS)
    if not df["dominio"].equals(urls["dominio"]):
        raise SystemExit("Arquivos fora de sincronia: rode src.limpeza e src.exploracao.")
    df["host"] = urls["url"].map(host_normalizado)
    return df


def carregar_tranco(conhecidos: set):
    """Domínios legítimos do Tranco para validação e treino.

    Ficam de fora os domínios do teste externo e os que já estão no PhiUSIIL.
    """
    if not TRANCO.exists():
        raise SystemExit(f"Falta o arquivo {TRANCO}")
    lista = pd.read_csv(TRANCO, header=None, names=["posicao", "dominio"])
    # mesma amostra usada em src.teste_externo
    teste = lista.sample(min(TESTE_TRANCO, len(lista)), random_state=SEMENTE)
    resto = lista.drop(teste.index).sample(frac=1, random_state=SEMENTE)

    def dominio(texto):
        try:
            return dominio_registrado(texto)
        except URLInvalida:
            return None

    usados = set(conhecidos) | {dominio(str(t)) for t in teste["dominio"]}
    linhas = []
    for texto in resto["dominio"].astype(str):
        nome = dominio(texto)
        if nome is None or nome in usados:
            continue
        usados.add(nome)  # um host por domínio
        linhas.append({
            **extrair_caracteristicas(texto),
            "host": host_normalizado(texto),
            "dominio": nome,
            "phishing": 0,
        })
        if len(linhas) == VALIDACAO_TRANCO + TREINO_TRANCO:
            break
    df = pd.DataFrame(linhas)
    return df.iloc[:VALIDACAO_TRANCO], df.iloc[VALIDACAO_TRANCO:]


def dividir(df: pd.DataFrame, fracao: float):
    """Divide sem repetir o mesmo domínio nas duas partes."""
    corte = GroupShuffleSplit(n_splits=1, test_size=fracao, random_state=SEMENTE)
    a, b = next(corte.split(df, groups=df["dominio"]))
    return df.iloc[a], df.iloc[b]


def avaliar(modelo, x, y) -> dict:
    prob = modelo.predict_proba(x)[:, 1]
    vn, fp, fn, vp = confusion_matrix(y, prob >= 0.5, labels=[0, 1]).ravel()
    return {
        "recall": vp / (vp + fn),
        "precisao": vp / (vp + fp) if vp + fp else 0.0,
        "falsos_positivos": fp / (fp + vn),
        "pr_auc": average_precision_score(y, prob),
    }


def main() -> None:
    df = carregar()
    colunas = [c for c in df.columns if c not in ("phishing", "dominio", "host")]

    # 60% treino, 20% validação, 20% teste
    resto, teste = dividir(df, 0.20)
    treino, validacao = dividir(resto, 0.25)

    print("Preparando os domínios do Tranco...")
    tranco_val, tranco_treino = carregar_tranco(set(df["dominio"]))
    treino = pd.concat([treino, tranco_treino], ignore_index=True)
    print(f"  {len(tranco_treino)} no treino, {len(tranco_val)} na validação")

    modelos = {
        "regressao_logistica": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=1000, class_weight="balanced"),
        ),
        "naive_bayes": GaussianNB(),
        "arvore": DecisionTreeClassifier(
            max_depth=10, min_samples_leaf=20,
            class_weight="balanced", random_state=SEMENTE,
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=100, max_depth=12, min_samples_leaf=20,
            class_weight="balanced", random_state=SEMENTE, n_jobs=-1,
        ),
        "gradient_boosting": HistGradientBoostingClassifier(
            class_weight="balanced", random_state=SEMENTE,
        ),
    }

    # pedaços de 2 a 5 letras do host, somados às características
    modelos["ngramas_host"] = make_pipeline(
        ColumnTransformer([
            ("texto", TfidfVectorizer(
                analyzer="char", ngram_range=(2, 5), min_df=3, sublinear_tf=True,
            ), "host"),
            ("numeros", StandardScaler(), colunas),
        ]),
        LogisticRegression(alpha=0.25, max_iter=2000, class_weight="balanced"),
    )
    entradas = {nome: colunas for nome in modelos}
    entradas["ngramas_host"] = colunas + ["host"]

    resultados = {}
    for nome, modelo in modelos.items():
        print(f"Treinando {nome}...")
        x = entradas[nome]
        modelo.fit(treino[x], treino["phishing"])
        resultados[nome] = avaliar(modelo, validacao[x], validacao["phishing"])
        prob_tranco = modelo.predict_proba(tranco_val[x])[:, 1]
        resultados[nome]["fp_tranco"] = (prob_tranco >= 0.5).mean()
        # a PR-AUC usada na escolha também considera o Tranco
        junto = pd.concat([validacao, tranco_val])
        resultados[nome]["pr_auc"] = average_precision_score(
            junto["phishing"], modelo.predict_proba(junto[x])[:, 1]
        )

    tabela = pd.DataFrame(resultados).T
    METRICAS.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(METRICAS)
    print("\nValidação:")
    print(tabela.round(3).to_string())

    # a PR-AUC compara os modelos sem depender do limite de decisão
    melhor = tabela["pr_auc"].idxmax()

    print(f"\nEscolhido: {melhor}")
    print("Teste (dados não usados na escolha):")
    for nome, valor in avaliar(modelos[melhor], teste[entradas[melhor]], teste["phishing"]).items():
        print(f"  {nome}: {valor:.3f}")

    MODELO.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"modelo": modelos[melhor], "colunas": entradas[melhor]}, MODELO, compress=3)
    print(f"\nModelo salvo em {MODELO}")


if __name__ == "__main__":
    main()