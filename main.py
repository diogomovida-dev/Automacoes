import streamlit as st
import os
from auth import logout
from access import USERS

# 1. Configuração ÚNICA e IMUTÁVEL
st.set_page_config(
    page_title="Gestão de Desmobilização",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Inicialização Segura
if "logged" not in st.session_state:
    st.session_state.logged = False
if "user" not in st.session_state:
    st.session_state.user = None
if "pages" not in st.session_state:
    st.session_state.pages = []

# -------- CSS (Esconde a sidebar enquanto não logado) --------
sidebar_display = "none" if not st.session_state.logged else "block"
st.markdown(f"""
<style>
    /* 1. Esconde a Sidebar se não logado */
    [data-testid="stSidebar"] {{ display: {sidebar_display}; }}
    
    /* 2. Header da Movida */
    header[data-testid="stHeader"] {{ 
        background-color: #F26523 !important; 
    }}
    header[data-testid="stHeader"]::after {{
        content: "Painel de Automações - Movida";
        position: absolute; left: 50%; transform: translateX(-50%);
        font-size: 25px; font-weight: 600; color: white;
        white-space: nowrap;
    }}

    /* 3. Esconde Menus e Settings */
    #MainMenu {{visibility: hidden !important;}}
    header[data-testid="stHeader"] button[aria-haspopup="menu"],
    header[data-testid="stHeader"] button[data-testid="stBaseButton-headerNoPadding"],
    button[kind="header"] {{ 
        display: none !important; 
    }}

    /* 4. O BOTÃO DE LOGIN (O "Pulo do Gato") */
    /* Usamos o seletor de classe base para garantir a cor */
    div[data-testid="stFormSubmitButton"] > button {{
        background-color: #F26523 !important;
        color: white !important;
        border: none !important;
        width: 100%;
        padding: 10px;
        transition: 0.3s;
    }}

    div[data-testid="stFormSubmitButton"] > button:hover {{
        background-color: #d4561d !important;
        color: white !important;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
    }}

    /* 5. Remove a borda vermelha/azul de foco que o Streamlit coloca */
    button:focus, button:active {{
        outline: none !important;
        box-shadow: none !important;
    }}
</style>
""", unsafe_allow_html=True)

# -------- LÓGICA DE LOGIN --------
if not st.session_state.logged:
    st.title("Conecte-se")
    with st.form("login_in"):
        username = st.text_input("Usuário")
        password = st.text_input("Senha", type="password")
        submit = st.form_submit_button("Entrar", type="primary", use_container_width=True)

    if submit:
        user = USERS.get(username)
        if user and user["password"] == password:
            st.session_state.logged = True
            st.session_state.user = user
            st.session_state.pages = user["pages"]
            st.rerun()
        else:
            st.error("Usuário ou senha inválidos")
    st.stop()

# -------- ÁREA LOGADA --------

# 3. Montagem das Páginas
pages_list = []
for path, title, icon in st.session_state.pages:
    if os.path.isfile(path):
        pages_list.append(st.Page(path, title=title, icon=icon))

if not pages_list:
    st.error("Nenhuma página disponível.")
    st.stop()

# 4. Configuração da Navegação
pg = st.navigation(pages_list)

# 5. SIDEBAR (Deve ser definida ANTES do pg.run())
with st.sidebar:
    st.write(f"👤 Usuário: :orange[{st.session_state.user['name']}]")
    if st.button("Sair 🚪", use_container_width=True):
        st.session_state.logged = False
        st.session_state.user = None
        st.rerun()

# 6. Execução final
pg.run()