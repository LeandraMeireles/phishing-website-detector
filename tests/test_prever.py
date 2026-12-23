import socket

import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.features import URLInvalida, extrair_caracteristicas, host_normalizado
from src.prever import analisar, faixa


@pytest.fixture(scope="module")
def salvo():
    """Modelo minúsculo, no mesmo formato do treino."""
    urls = ["exemplo.com", "escola.org", "login-pay.teste.test", "secure-123.falso.test"]
    x = pd.DataFrame(
        [{**extrair_caracteristicas(u), "host": host_normalizado(u)} for u in urls]
    )
    numeros = [c for c in x.columns if c != "host"]
    modelo = make_pipeline(
        ColumnTransformer([
            ("texto", TfidfVectorizer(analyzer="char", ngram_range=(2, 3)), "host"),
            ("numeros", StandardScaler(), numeros),
        ]),
        LogisticRegression(),
    ).fit(x, [0, 0, 1, 1])
    return {"modelo": modelo, "colunas": list(x.columns)}


@pytest.mark.parametrize("pontos, nome", [
    (0, "Baixo risco"), (29, "Baixo risco"), (30, "Suspeito"),
    (69, "Suspeito"), (70, "Possível phishing"), (100, "Possível phishing"),
])
def test_faixas(pontos, nome):
    assert faixa(pontos) == nome


def test_analisar_sem_acessar_a_rede(salvo, monkeypatch):
    def bloqueado(*args, **kwargs):
        raise AssertionError("tentou acessar a rede")

    monkeypatch.setattr(socket, "getaddrinfo", bloqueado)
    monkeypatch.setattr(socket, "gethostbyname", bloqueado)
    monkeypatch.setattr(socket.socket, "connect", bloqueado)
    r = analisar("http://login-pay.novo.test/x", salvo)
    assert 0 <= r["pontuacao"] <= 100
    assert r["host"] == "login-pay.novo.test"
    assert r["sinais"] or r["trechos"]


def test_url_invalida(salvo):
    with pytest.raises(URLInvalida):
        analisar("abc", salvo)