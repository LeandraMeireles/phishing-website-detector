import pytest

from src.features import URLInvalida, dominio_registrado, extrair_caracteristicas


@pytest.mark.parametrize("url", [
    "", "   ", "abc", "http://", "ftp://exemplo.com", "exem plo.com",
    "http://[abc", "http://exemplo.com:99999", "http://a..com",
])
def test_url_invalida(url):
    with pytest.raises(URLInvalida):
        extrair_caracteristicas(url)


def test_www_e_esquema_nao_mudam_o_resultado():
    assert extrair_caracteristicas("https://www.exemplo.com.br/a") == \
        extrair_caracteristicas("exemplo.com.br")


def test_subdominios_e_dominio():
    url = "http://login.seguro.exemplo.com.br/x"
    assert extrair_caracteristicas(url)["qtd_subdominios"] == 2
    assert dominio_registrado(url) == "exemplo.com.br"


def test_ip():
    assert extrair_caracteristicas("http://192.168.0.1/login")["eh_ip"] == 1