import streamlit as st
import time

st.markdown("# :orange[Diogo]")
# st.sidebar.markdown("# :green[Admin] 🎈") 

progress_text = ":orange[Processando dados.....]"
my_bar = st.progress(0, text=progress_text)

for percent_complete in range(100):
    time.sleep(0.01)
    my_bar.progress(percent_complete + 1, text=progress_text)
time.sleep(1)
my_bar.empty()
st.button(":orange[START]")