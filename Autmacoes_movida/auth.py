import streamlit as st

def logout():
    st.session_state.logged = False
    st.session_state.user = None
    st.session_state.pages = []
    st.rerun()
