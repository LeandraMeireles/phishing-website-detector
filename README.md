# Phishing Website Detector

Estima o risco de phishing de uma URL analisando **apenas o texto do host** (o nome do site). O endereço analisado nunca é acessado.

> O resultado é uma estimativa. Baixo risco não significa site seguro.

**Situação:** dados, treino e avaliação prontos. App em Streamlit ainda por fazer.

## Como funciona

1. A URL é validada e o host é extraído. O `www.`, o caminho e os parâmetros são ignorados.
2. São calculadas características do host (tamanho, hífens, dígitos, subdomínios, entropia etc.).
3. São comparados cinco algoritmos sobre essas características e uma sexta variação, que também lê pedaços de 2 a 5 letras do host.
4. O modelo com a maior PR-AUC na validação é salvo.

Faixas previstas para o app: menos de 30, baixo risco; de 30 a 69, suspeito; 70 ou mais, possível phishing. A pontuação é um indicador de risco, não uma probabilidade calibrada.

## Instalação (Windows)

    py -m venv .venv
    .venv\Scripts\activate
    py -m pip install -r requirements.txt

## Dados

Os dados não são versionados. Coloque os arquivos em `data/raw/`.

| Arquivo | Fonte | Uso |
|---|---|---|
| `PhiUSIIL_Phishing_URL_Dataset.csv` | PhiUSIIL (UCI 967), CC BY 4.0 | Treino, validação e teste |
| `tranco.csv` | https://tranco-list.eu | Exemplos legítimos no treino, validação e teste externo |

Para baixar o PhiUSIIL pelo script:

    py -m pip install ucimlrepo
    py -m src.baixar_dados

## Execução

Na pasta principal do projeto, nesta ordem:

    py -m src.limpeza        # limpa o PhiUSIIL
    py -m src.exploracao     # extrai características e gera gráficos
    py -m src.treino         # compara os modelos e salva o escolhido
    py -m src.limiar         # recall e falsos positivos por limite
    py -m src.teste_externo  # mede falsos positivos no Tranco
    py -m pytest             # testes

## Resultados

### Teste no PhiUSIIL (limite 50)

- Recall: 63,9%
- Falsos positivos: 3,6%

### Teste externo no Tranco

Foi usada a mesma amostra aleatória de até 10.000 domínios, com a semente 42. Após excluir hosts presentes no PhiUSIIL, 9.578 domínios foram avaliados. Esse teste mede somente falsos positivos; o Tranco não é uma fonte de exemplos de phishing.

| Alerta a partir de | Alertas no Tranco |
|---|---|
| 30 | 19,2% |
| 50 | 6,2% |
| 70 | 1,8% |

### O que aprendemos

A meta de 90% de recall não foi atingida: o recall medido no PhiUSIIL foi 63,9% no limite 50. Não há teste de recall com dados de fora; o teste externo usa apenas o Tranco para medir falsos positivos.

## Limitações

- Analisa só o host. Um site legítimo invadido, com a página maliciosa no caminho, pode passar.
- Não há teste de recall com dados de fora do PhiUSIIL.
- O teste no Tranco mede falsos positivos em domínios novos, mas do mesmo tipo de lista; parte do Tranco está no treino.
- O Tranco mede popularidade e não garante que um domínio seja seguro.
- Phishing muda com o tempo, e o desempenho tende a cair.

## Estrutura

    data/        dados originais e processados (fora do Git)
    src/         limpeza, características, treino e avaliação
    models/      modelo treinado (fora do Git)
    reports/     métricas e gráficos
    app/         interface Streamlit (a fazer)
    tests/       testes automatizados

## Créditos

- Prasad, A. e Chandra, S. PhiUSIIL Phishing URL Dataset. UCI Machine Learning Repository, 2024. CC BY 4.0.
- Le Pochat, V. et al. Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation. NDSS, 2019.