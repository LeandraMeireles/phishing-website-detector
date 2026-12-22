"""Etapa 2: cria a estrutura do Phishing Website Detector.

Rode dentro da pasta do projeto. Arquivos que já existem não são alterados.
"""
from pathlib import Path

PASTAS = [
    "data/raw", "data/processed", "notebooks", "src",
    "models", "reports", "app", "tests",
]

ARQUIVOS = {
    "requirements.txt": """\
pandas==3.1.2
numpy==2.5.5
scikit-learn==1.10.0
streamlit==1.69.0
tldextract==5.4.0
joblib==1.6.0
matplotlib==3.11.2
pytest==9.2.0
""",
    ".gitignore": """\
.venv/
__pycache__/
*.pyc
.pytest_cache/
.ipynb_checkpoints/
data/raw/*
data/processed/*
models/*
!data/raw/.gitkeep
!data/processed/.gitkeep
!models/.gitkeep
""",
    "README.md": """\
# Phishing Website Detector

Estima o risco de phishing de uma URL analisando apenas o texto, sem abrir o endereço.
O resultado é uma estimativa: baixo risco não significa site seguro.

## Instalação (Windows, Python 3.13)

    py -3.13 -m venv .venv
    .venv\\Scripts\\activate
    python -m pip install -r requirements.txt

## Dados

PhiUSIIL Phishing URL Dataset (UCI 967), licença CC BY 4.0.
Coloque o CSV em data/raw/.
""",
    "src/__init__.py": "",
}


def main() -> None:
    for pasta in PASTAS:
        Path(pasta).mkdir(parents=True, exist_ok=True)
        # o Git não guarda pastas vazias
        (Path(pasta) / ".gitkeep").touch()

    for nome, conteudo in ARQUIVOS.items():
        caminho = Path(nome)
        if caminho.exists():
            print(f"já existe, mantido: {nome}")
            continue
        caminho.write_text(conteudo, encoding="utf-8")
        print(f"criado: {nome}")


if __name__ == "__main__":
    main()