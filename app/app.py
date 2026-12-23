#Interface do detector.
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.features import URLInvalida  # noqa: E402
from src.prever import MODELO, analisar, carregar_modelo  # noqa: E402

AVISO = (
    "Isto é uma estimativa feita só pelo nome do site. Baixo risco não significa "
    "site seguro. Na dúvida, não informe senhas nem dados."
)

st.set_page_config(page_title="Detector de phishing", page_icon="🎣")
st.title("Detector de phishing")
st.write("Cole um endereço para estimar o risco. O site não é acessado.")

if not MODELO.exists():
    st.error("Modelo não encontrado. Rode antes: py -m src.treino")
    st.stop()

salvo = st.cache_resource(carregar_modelo)()

with st.form("analise"):
    url = st.text_input("Endereço (URL)", max_chars=2000)
    enviado = st.form_submit_button("Analisar")

if enviado:
    try:
        r = analisar(url, salvo)
    except URLInvalida as erro:
        st.error(str(erro))
    else:
        mostrar = {"Baixo risco": st.info, "Suspeito": st.warning}
        mostrar.get(r["faixa"], st.error)(
            f"**{r['faixa']}**: {r['pontuacao']} de 100"
        )
        st.progress(r["pontuacao"])
        st.write("Nome analisado:")
        st.code(r["host"], language=None)  # como código, para não virar link

        # em baixo risco, os pesos são pequenos ajustes: ficam recolhidos
        if r["faixa"] == "Baixo risco":
            area = st.expander("Detalhes técnicos da pontuação")
        else:
            area = st.container()
        with area:
            st.subheader("O que puxou a pontuação para cima")
            st.write(
                "São padrões estatísticos do modelo. Um item aparecer aqui "
                "não quer dizer que ele seja suspeito por si só."
            )
            for nome, valor, _ in r["sinais"]:
                st.write(f"- {nome}: {round(float(valor), 2):g}")
            if r["trechos"]:
                st.write("Trechos do nome que o modelo associa a phishing:")
                st.code("   ".join(r["trechos"]), language=None)
            if not r["sinais"] and not r["trechos"]:
                st.write("Nenhum sinal específico para listar.")

st.caption(AVISO)