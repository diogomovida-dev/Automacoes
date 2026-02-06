import streamlit as st
import os
from auth import logout
from access import USERS

# -------- CONFIG LOGIN --------
st.set_page_config(
    page_title="Login",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# -------- ESTADO --------
st.session_state.setdefault("logged", False)
st.session_state.setdefault("user", None)
st.session_state.setdefault("pages", [])

# -------- ESCONDER SIDEBAR NO LOGIN --------
if not st.session_state.logged:
    st.markdown("""
        <style>
        [data-testid="stSidebar"] { display: none; }
        </style>
    """, unsafe_allow_html=True)

st.set_page_config(
    page_title="Dashboard",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---- ESCONDER BOTÃO DEPLOY / SHARE ----
st.markdown("""
<style>
/* Remove APENAS o botão Deploy / Share */
button[kind="header"] {
    display: none;
}
</style>
""", unsafe_allow_html=True)



# -------- LOGIN --------
if not st.session_state.logged:
    st.title("Conecte-se")

    with st.form("login_in"):
        username = st.text_input("Usuário")
        password = st.text_input("Senha", type="password")
        submit = st.form_submit_button("Entrar", type="primary", use_container_width=True)

    if submit:
        user = USERS.get(username)

        if not username or not password:
            st.error("Informe usuário e senha")

        elif not user or user["password"] != password:
            st.error("Usuário ou senha inválidos")

        else:
            st.session_state.logged = True
            st.session_state.user = user
            st.session_state.pages = user["pages"]
            st.rerun()

    st.stop()

# -------- CONFIG APP --------
st.set_page_config(
    page_title="Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------- CONSTRUIR PÁGINAS COM VALIDAÇÃO --------
pages = []

for item in st.session_state.pages:
    if not isinstance(item, tuple) or len(item) != 3:
        st.error(f"Configuração inválida de página: {item}")
        continue

    path, title, icon = item

    if not os.path.isfile(path):
        st.error(f"Arquivo não encontrado: {path}")
        continue

    pages.append(st.Page(path, title=title, icon=icon))

if not pages:
    st.error("Nenhuma página válida encontrada para este usuário.")
    st.stop()

pg = st.navigation(pages)
pg.run()

# -------- SIDEBAR --------
# st.sidebar.divider()
st.sidebar.write(f"👤 {st.session_state.user['name']}")

if st.sidebar.button("Sair 🚪"):
    logout()
