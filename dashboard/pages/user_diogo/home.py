import streamlit as st
import pandas as pd
import openpyxl
from urllib.parse import quote
from time import sleep
import time
import subprocess
import sys
import os
import tempfile
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

# Configuração da Página
st.set_page_config(page_title="Gestão de Desmobilização", layout="centered")

st.markdown("# :orange[Automação WhatsApp]")

# Informações adicionais 
st.markdown("---")
st.markdown("### 📌 Instr uções:")
st.markdown("""
1. Faça upload da planilha Excel com as colunas: PLACA, MODELO, TELEFONE
2. Clique em INICIAR AUTOMAÇÃO para começar
3. Escaneie o QR Code do WhatsApp Web na janela que abrir
4. Aguarde o envio automático das mensagens
""")


# Função para processar os dados com cache
@st.cache_data
def processar_dados(arquivo_bytes):
    """Processa o arquivo Excel e retorna as mensagens por número"""
    try:
        # Salvar arquivo temporariamente
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            tmp_file.write(arquivo_bytes)
            tmp_path = tmp_file.name
        
        # Carregar workbook
        workbook = openpyxl.load_workbook(tmp_path, data_only=True)
        
        # Verificar se a planilha existe
        if 'Planilha1' not in workbook.sheetnames:
            os.unlink(tmp_path)
            return None, False, "A planilha deve conter uma aba chamada 'Planilha1'"
        
        pagina_clientes = workbook['Planilha1']
        mensagens_por_numero = {}
        
        for linha in pagina_clientes.iter_rows(min_row=2):
            try:
                if len(linha) >= 5:  # Verificar se tem colunas suficientes
                    placa = linha[0].value
                    modelo = linha[1].value
                    telefone = linha[2].value
                    
                    if telefone and placa and modelo:  # Verificar se campos obrigatórios existem
                        # Converter telefone para string e limpar
                        telefone = str(telefone).strip()
                        # Remover caracteres não numéricos
                        telefone = ''.join(filter(str.isdigit, telefone))
                        
                        # Adicionar 55 se não tiver
                        if not telefone.startswith('55'):
                            telefone = '55' + telefone
                        
                        corpo_base = (
                            "Olá!!! Sou o Diogo da Movida, tudo bem?.\n\n"
                            "Poderia por favor, confirmar se as placas abaixo estão em sua oficina?\n\n"
                            "Se sim, qual a data de entrada?\n\n"
                            "O checklist VEX já foi realizado? Se ainda não, poderia por favor realizar?\n\n"
                        )
                        
                        msg_veiculo = f"Placa: {placa} - Modelo: {modelo}"
                        
                        if telefone not in mensagens_por_numero:
                            mensagens_por_numero[telefone] = f"{corpo_base}{msg_veiculo}"
                        else:
                            mensagens_por_numero[telefone] += f"\n{msg_veiculo}"
            except Exception as e:
                print(f"Erro ao processar linha: {e}")
                continue
        
        # Limpar arquivo temporário
        os.unlink(tmp_path)
        
        if not mensagens_por_numero:
            return None, False, "Nenhum dado válido encontrado na planilha"
        
        return mensagens_por_numero, True, f"Dados processados com sucesso! {len(mensagens_por_numero)} números identificados."
    
    except Exception as e:
        return None, False, f"Erro ao processar dados: {str(e)}"

# Função para criar script de automação
def criar_script_automacao(mensagens_por_numero):
    """Cria um script Python temporário para executar a automação Selenium"""
    
    # Converter o dicionário para string de forma segura
    import json
    mensagens_json = json.dumps(mensagens_por_numero, ensure_ascii=False)
    
    script_content = f'''# -*- coding: utf-8 -*-
import sys
import os
import time
from urllib.parse import quote
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import json

# Dados das mensagens
mensagens_por_numero = {mensagens_json}

def enviar_mensagens():
    driver = None
    try:
        print("Iniciando configuração do Chrome...")
        
        # Configuração do Selenium
        service = Service(ChromeDriverManager().install())
        options = webdriver.ChromeOptions()
        
        # Opções para evitar problemas
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Iniciar o driver
        print("Abrindo Chrome...")
        driver = webdriver.Chrome(service=service, options=options)
        driver.get('https://web.whatsapp.com/')
        
        print("\\n" + "="*50)
        print("POR FAVOR, ESCANEIE O QR CODE DO WHATSAPP WEB")
        print("="*50 + "\\n")
        
        # Aguardar login
        wait = WebDriverWait(driver, 120)
        wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')))
        print("\\n✅ Login efetuado com sucesso!")
        
        # Envio das mensagens
        total = len(mensagens_por_numero)
        print(f"\\n📤 Iniciando envio de {{total}} mensagens...\\n")
        
        for i, (telefone, mensagem) in enumerate(mensagens_por_numero.items(), 1):
            try:
                print(f"[{{i}}/{{total}}] Enviando para {{telefone}}...")
                
                link = f'https://web.whatsapp.com/send?phone={{telefone}}&text={{quote(mensagem)}}'
                driver.get(link)
                
                # Aguardar campo de texto
                campo_texto = wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]')))
                
                time.sleep(3)
                campo_texto.send_keys(Keys.ENTER)
                
                print(f"  ✅ Mensagem enviada!")
                time.sleep(5)
                
            except Exception as e:
                print(f"  ❌ Erro: {{str(e)}}")
                with open('erros.csv', 'a', encoding='utf-8') as arquivo:
                    arquivo.write(f'{{telefone}},{{str(e)}}\\n')
        
        print("\\n✅ Processo finalizado com sucesso!")
        
    except Exception as e:
        print(f"\\n❌ Erro fatal: {{str(e)}}")
    finally:
        if driver:
            time.sleep(5)
            driver.quit()
            print("\\n🔒 Navegador fechado.")

if __name__ == "__main__":
    enviar_mensagens()
    input("\\nPressione Enter para fechar...")
'''
    
    # Criar arquivo temporário
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.py', encoding='utf-8') as f:
        f.write(script_content)
        return f.name

# Interface do Streamlit
st.markdown("### 📎 Upload da Planilha")
st.info("A planilha deve conter as colunas: PLACA, MODELO, TELEFONE nas primeiras colunas")

arquivo = st.file_uploader(
    "Selecione o arquivo Excel",
    type=["xlsx", "xls"],
    key="file_uploader"
)

# Inicializar session state
if 'arquivo_processado' not in st.session_state:
    st.session_state.arquivo_processado = False
if 'mensagens_dict' not in st.session_state:
    st.session_state.mensagens_dict = None
if 'iniciar_automacao' not in st.session_state:
    st.session_state.iniciar_automacao = False

# Processar arquivo quando carregado
if arquivo is not None and not st.session_state.arquivo_processado:
    # Ler e mostrar prévia do arquivo
    df = pd.read_excel(arquivo)
    st.success("✅ Arquivo carregado com sucesso!")
    
    with st.expander("📊 Visualizar dados carregados"):
        st.dataframe(df.head(10))
        st.caption(f"Total de linhas: {len(df)}")
    
    # Processar dados
    with st.spinner("🔄 Processando dados..."):
        arquivo_bytes = arquivo.getvalue()
        mensagens_dict, sucesso, mensagem = processar_dados(arquivo_bytes)
        
        if sucesso:
            st.session_state.mensagens_dict = mensagens_dict
            st.session_state.arquivo_processado = True
            st.success(f"✅ {mensagem}")
            
            # Mostrar exemplo das mensagens
            with st.expander("📝 Visualizar mensagens que serão enviadas"):
                for telefone, msg in list(mensagens_dict.items())[:3]:
                    st.markdown(f"**Telefone:** {telefone}")
                    st.text(msg[:200] + "..." if len(msg) > 200 else msg)
                    st.divider()
                if len(mensagens_dict) > 3:
                    st.caption(f"... e mais {len(mensagens_dict) - 3} números")
        else:
            st.error(f"❌ {mensagem}")
            st.session_state.mensagens_dict = None
            st.session_state.arquivo_processado = False

# Botão START - SEMPRE VISÍVEL
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    if st.session_state.mensagens_dict is not None and st.session_state.arquivo_processado:
        if st.button("🚀 INICIAR AUTOMAÇÃO", type="primary", use_container_width=True):
            st.session_state.iniciar_automacao = True
    else:
        st.button("🚀 INICIAR AUTOMAÇÃO", disabled=True, use_container_width=True)
        if arquivo is None:
            st.caption("👆 Faça o upload de um arquivo primeiro")
        elif st.session_state.mensagens_dict is None:
            st.caption("⚠️ Arquivo inválido ou sem dados")

# Executar automação quando o botão for clicado
if st.session_state.iniciar_automacao and st.session_state.mensagens_dict is not None:
    st.markdown("---")
    st.markdown("## 🤖 Executando Automação")
    
    # Barra de progresso
    progress_text = "Preparando ambiente e iniciando robô..."
    my_bar = st.progress(0, text=progress_text)
    
    for percent_complete in range(100):
        time.sleep(0.01)
        my_bar.progress(percent_complete + 1, text=progress_text)
    
    my_bar.empty()
    
    try:
        # Criar script de automação
        with st.spinner("📝 Criando script de automação..."):
            script_path = criar_script_automacao(st.session_state.mensagens_dict)
        
        st.info("🚀 Iniciando automação... Uma janela do Chrome será aberta para o WhatsApp Web.")
        st.warning("📷 Escaneie o QR Code quando a janela do Chrome abrir!")
        
        # Executar script em novo processo
        if sys.platform == 'win32':
            processo = subprocess.Popen(
                [sys.executable, script_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        else:
            processo = subprocess.Popen(
                [sys.executable, script_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
        
        st.success("✅ Robô iniciado com sucesso! Verifique a janela do Chrome.")
        
        # Área para mostrar logs
        with st.expander("📋 Ver logs da automação", expanded=True):
            log_area = st.empty()
            logs = []
            
            # Mostrar instruções
            st.info("A automação está rodando. Acompanhe o progresso na janela do Chrome.")
            
            # Botão para finalizar
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                if st.button("🛑 FINALIZAR AUTOMAÇÃO"):
                    processo.terminate()
                    st.warning("Automação finalizada pelo usuário.")
                    st.session_state.iniciar_automacao = False
                    st.rerun()
        
        # Reset do botão após iniciar (opcional - comentar se quiser manter o estado)
        # st.session_state.iniciar_automacao = False
                
    except Exception as e:
        st.error(f"❌ Erro ao tentar iniciar a automação: {str(e)}")
        st.session_state.iniciar_automacao = False


# Rodapé
st.markdown("---")
col1, col2, col3 = st.columns([1, 3, 1])
with col2:
    st.caption("Analista Resp: Diogo Nogueira & Eduardo Neves | Área: Desmobilização")