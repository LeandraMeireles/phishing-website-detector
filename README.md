# Phishing Website Detector

Estima o risco de phishing de uma URL analisando apenas o texto, sem abrir o endereço.
O resultado é uma estimativa: baixo risco não significa site seguro.

## Instalação (Windows, Python 3.13)

    py -3.14 -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt

## Dados

PhiUSIIL Phishing URL Dataset (UCI 967), licença CC BY 4.0.
Coloque o CSV em data/raw/.
