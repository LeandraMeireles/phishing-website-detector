# Detector de phishing

Um site que estima se um endereço (URL) pode ser de **phishing**, ou seja, uma página falsa criada para roubar senhas e dados.

Este é o **meu primeiro site feito dessa forma**. Sou iniciante e usei o projeto para aprender a trabalhar com dados, treinar um modelo e montar uma interface.

> O resultado é uma estimativa. "Baixo risco" não significa que o site é seguro.

## Como é o site

Você cola um endereço e clica em **Analisar**. O site mostra uma pontuação de 0 a 100 e uma faixa de risco.

![Tela do detector analisando github.com, com baixo risco e 17 de 100](reports/app_resultado.png)

| Pontuação | Faixa |
|---|---|
| 0 a 29 | Baixo risco |
| 30 a 69 | Suspeito |
| 70 a 100 | Possível phishing |

Abrindo os **detalhes técnicos**, dá para ver o que puxou a pontuação para cima:

![Detalhes técnicos com características e trechos do nome](reports/app_detalhes.png)

Esses itens são padrões que o modelo aprendeu, não provas de fraude. No exemplo, o `github.com` ficou com baixo risco, mesmo com alguns itens na lista.

## Como funciona

1. O programa separa o **nome do site** (por exemplo, `github.com`). O resto do endereço é ignorado.
2. Ele mede características desse nome: tamanho, pontos, hífens, números, subdomínios etc.
3. Um modelo de aprendizado de máquina calcula a pontuação.

**O endereço analisado nunca é acessado.** Só o texto é lido.

## O que os dados mostram

O gráfico compara a média de sites legítimos (azul) e de phishing (vermelho) na base PhiUSIIL.

![Gráficos comparando sites legítimos e de phishing](reports/comparacao_por_classe.png)

Na média, os nomes de phishing são mais longos e têm mais pontos, hífens, números e subdomínios. Algumas situações, como usar um número IP, são raras mesmo entre os phishings (menos de 1%).

O gráfico mostra 9 das 13 características. As outras quatro:

| Característica (média) | Legítimos | Phishing |
|---|---|---|
| Variedade de caracteres (entropia) | 3,30 | 3,57 |
| Maior trecho entre pontos | 10,9 | 13,7 |
| Palavras como "login" ou "secure" | 0,005 | 0,049 |
| Em hospedagem aberta a qualquer pessoa | 0,08% | 26,5% |

A última é uma das maiores diferenças: são endereços criados em plataformas como o `github.io`.

## O modelo

Comparei cinco algoritmos: regressão logística, Naive Bayes, árvore de decisão, random forest e gradient boosting. Depois testei uma sexta opção, que além das características lê pedaços de 2 a 5 letras do nome. Ela teve o melhor resultado na validação e é a usada no site.

## Resultados

Duas medidas importam aqui:

- **Recall:** de cada 100 phishings, quantos o modelo pega.
- **Falsos positivos:** de cada 100 sites legítimos, quantos recebem alerta por engano.

Com alerta a partir de 50 pontos:

**Na base PhiUSIIL** (dados separados para teste), o modelo teve **63,9% de recall** e **3,6% de falsos positivos**.

**Com domínios populares do Tranco** (9.578 domínios que não estavam no PhiUSIIL, lista de 22/12/2026), 6,2% receberam alerta.

A meta era ter pelo menos 90% de recall e **não foi atingida**. Também não há teste de recall com dados de fora da base.

Um aprendizado importante: treinando só com o PhiUSIIL, 22,8% dos domínios do Tranco recebiam alerta. Incluindo exemplos do Tranco no treino, caiu para 6,2%.

## Como rodar (Windows)

    py -m venv .venv
    .venv\Scripts\activate
    py -m pip install -r requirements.txt

Coloque em `data/raw/` os arquivos abaixo (eles não vão para o GitHub):

| Arquivo | De onde vem |
|---|---|
| `PhiUSIIL_Phishing_URL_Dataset.csv` | `py -m src.baixar_dados` |
| `tranco.csv` | https://tranco-list.eu |

Depois rode, nesta ordem:

    py -m src.limpeza
    py -m src.exploracao
    py -m src.treino
    py -m src.teste_externo
    py -m streamlit run app/app.py

Para rodar os testes: `py -m pytest`. Para ver recall e falsos positivos por pontuação: `py -m src.limiar`.

## Limitações

- Só olha o nome do site. Um site verdadeiro invadido pode passar.
- O modelo dá algum peso a trechos como "github", provavelmente por causa de phishing em plataformas de hospedagem.
- A pontuação é um indicador, não a chance real de ser phishing.
- O recall só foi medido na base PhiUSIIL.
- Parte do Tranco foi usada no treino. O teste usa domínios diferentes, mas do mesmo tipo de lista.
- Estar entre os domínios populares do Tranco não garante que um site seja seguro.
- Golpes mudam com o tempo, e o modelo tende a piorar.

## Organização das pastas

    app/       o site (Streamlit)
    src/       código de limpeza, treino e previsão
    tests/     testes automatizados
    reports/   gráficos, imagens e resultados
    data/      dados (fora do GitHub)
    models/    modelo treinado (fora do GitHub)

## Próximos passos

- Medir o recall com dados de fora da base, respeitando os termos da fonte.
- Guardar o histórico das análises.

## O que aprendi com este projeto

**Planejamento**
- Definir o problema, os requisitos e uma meta antes de programar.
- Verificar a licença e os termos de uma fonte de dados antes de usá-la.

**Dados**
- Limpar uma base, remover repetidos e conferir o que cada classe significa.
- Perceber vieses: na base, todos os sites legítimos começavam com `https://www.`, um atalho que enganaria o modelo.

**Aprendizado de máquina**
- Separar treino, validação e teste, sem repetir o mesmo domínio entre eles.
- Comparar algoritmos e medir recall, precisão e falsos positivos, em vez de olhar uma única nota.
- Entender que um bom resultado em uma base pode não se repetir em dados diferentes.

**Programação e ferramentas**
- Organizar o código em pastas, usar ambiente virtual e escrever testes automatizados.
- Criar uma interface com Streamlit.
- Usar Git e GitHub: commits, envio e conferência do que não deve ser publicado.
- Ler mensagens de erro e resolver um passo de cada vez.

**O mais importante:** dizer com clareza o que o projeto faz e o que ele não faz. A meta de 90% não foi atingida, e isso também foi um aprendizado.

## Créditos

- Prasad, A. e Chandra, S. PhiUSIIL Phishing URL Dataset. UCI Machine Learning Repository, 2024. CC BY 4.0.
- Le Pochat, V. et al. Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation. NDSS, 2019.