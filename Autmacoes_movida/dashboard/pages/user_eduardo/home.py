import streamlit as st


import streamlit as st
import pandas as pd
import time
import subprocess
import sys

# Configuração da Página
st.set_page_config(page_title="Gestão de Desmobilização", layout="centered")

st.markdown("# :orange[Automação 01]")


# --- O Caminho Exato do seu Script ---
# Usamos o 'r' antes das aspas para o Python aceitar as barras invertidas do Windows


arquivo = st.file_uploader(
    "Envie sua planilha",
    type=["xlsx", "xls"]
)

if arquivo is not None:
    df = pd.read_excel(arquivo)
    st.success("Arquivo carregado com sucesso!")
    st.dataframe(df)
    
CAMINHO_SCRIPT = df

col1, col2 = st.columns([5,1])

clicked = False

with col2:
    clicked = st.button(":orange[START] ▶️", use_container_width=True)

# 👇 fora da coluna
if clicked:

    progress_text = "Preparando ambiente e iniciando robô..."
    my_bar = st.progress(0, text=progress_text)

    for percent_complete in range(100):
        time.sleep(0.01)
        my_bar.progress(percent_complete + 1, text=progress_text)

    time.sleep(0.5)
    my_bar.empty()

    try:
        st.info(f"🚀 Iniciando script em: {CAMINHO_SCRIPT}")
        subprocess.Popen([sys.executable, CAMINHO_SCRIPT])
        st.success("✅ Robô iniciado com sucesso! Verifique a janela do Chrome.")
    except Exception as e:
        st.error(f"❌ Erro ao tentar abrir o script: {e}")



st.caption("Analista Resp: Diogo Nogueira & Eduardo Neves | Área: Desmobilização")