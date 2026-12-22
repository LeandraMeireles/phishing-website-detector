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
| `openphish.txt` | https://openphish.com | Só teste externo |

Para baixar o PhiUSIIL pelo script:

    py -m pip install ucimlrepo
    py -m src.baixar_dados

Leia os [termos do OpenPhish](https://openphish.com/terms.html) antes de usar. O feed não pode ser redistribuído sem autorização, e o uso é restrito a fins não comerciais, como pesquisa pessoal ou acadêmica.

## Execução

Na pasta principal do projeto, nesta ordem:

    py -m src.limpeza        # limpa o PhiUSIIL
    py -m src.exploracao     # extrai características e gera gráficos
    py -m src.treino         # compara os modelos e salva o escolhido
    py -m src.limiar         # recall e falsos positivos por limite
    py -m src.teste_externo  # avalia com Tranco e OpenPhish
    py -m pytest             # testes

## Resultados

### Teste externo (22/12/2026)

277 hosts do OpenPhish e 9.578 domínios do Tranco, sem hosts presentes no PhiUSIIL. Os domínios do Tranco usados aqui ficaram fora do treino.

| Alerta a partir de | Phishing detectado (OpenPhish) | Alertas no Tranco |
|---|---|---|
| 30 | 95,3% | 19,2% |
| 50 | 91,3% | 6,2% |
| 70 | 88,8% | 1,8% |

### Teste no PhiUSIIL (limite 50)

Preencher com a saída de `py -m src.treino`:

- Modelo escolhido: _a preencher_
- Recall: _a preencher_
- Precisão: _a preencher_
- Falsos positivos: _a preencher_

### O que aprendemos

Treinando só com o PhiUSIIL, os alertas no Tranco eram de 22,8% no limite 50. Ao incluir domínios do Tranco como exemplos legítimos, caíram para 6,2%, e a detecção no OpenPhish passou de 94,9% para 91,3%.

## Limitações

- Analisa só o host. Um site legítimo invadido, com a página maliciosa no caminho, pode passar.
- O teste com o OpenPhish usa o feed de um único dia, uma amostra pequena.
- O teste externo foi consultado mais de uma vez durante o desenvolvimento.
- Parte do Tranco está no treino, então o teste com ele mede domínios novos, mas do mesmo tipo de lista.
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
- OpenPhish Community Feed.