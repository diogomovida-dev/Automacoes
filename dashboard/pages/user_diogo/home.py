import streamlit as st
import time
import subprocess
import sys

# Configuração da Página
st.set_page_config(page_title="Gestão de Desmobilização", layout="centered")

st.markdown("# :orange[Painel de Automação - Movida]")
st.caption("Analista Resp: Eduardo Neves | Área: Desmobilização")

# --- O Caminho Exato do seu Script ---
# Usamos o 'r' antes das aspas para o Python aceitar as barras invertidas do Windows
CAMINHO_SCRIPT = r"C:\Users\eduardo.neves\Documents\Autmacoes_movida\Automacoes_selenium\C.A\ABRIR_OS\abrir_os.py"

if st.button(":orange[START] ▶️"):
    
    # 1. Barra de Progresso Visual
    progress_text = "Preparando ambiente e iniciando robô..."
    my_bar = st.progress(0, text=progress_text)

    for percent_complete in range(100):
        time.sleep(0.01)
        my_bar.progress(percent_complete + 1, text=progress_text)
    
    time.sleep(0.5)
    my_bar.empty()

    # 2. Disparar a Automação
    try:
        st.info(f"🚀 Iniciando script em: {CAMINHO_SCRIPT}")
        
        # O subprocess usa o 'sys.executable' para garantir que o robô rode 
        # usando o mesmo Python (e as mesmas libs) que o dashboard.
        subprocess.Popen([sys.executable, CAMINHO_SCRIPT])
        
        st.success("✅ Robô iniciado com sucesso! Verifique a janela do Chrome.")
        
    except Exception as e:
        st.error(f"❌ Erro ao tentar abrir o script: {e}")