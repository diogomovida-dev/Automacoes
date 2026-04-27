import openpyxl
from urllib.parse import quote
from time import sleep

import pandas as pd
import streamlit as st

import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

# --- 1. PROCESSAMENTO DOS DADOS ---
numeros_enviados = set()
mensagens_por_numero = {}

arquivo = st.file_uploader(
    "Envie sua planilha",
    type=["xlsx", "xls"]
)

if arquivo is not None:
    df = pd.read_excel(arquivo)
    st.success("Arquivo carregado com sucesso!")
    st.dataframe(df)

# Adicione o data_only=True
try:
    caminho_arquivo = df
    workbook = openpyxl.load_workbook(caminho_arquivo, data_only=True)
    pagina_clientes = workbook['Planilha1']
except Exception as e:
    print(f"Erro ao abrir Excel: {e}")
    exit()

for linha in pagina_clientes.iter_rows(min_row=2):
    placa = linha[0].value
    modelo = linha[1].value
    telefone = linha[2].value
    sla = linha[3]. value
    tratativa = linha[4].value

    # if not telefone: continue

    # mensagem_extra = ""

    # if tratativa == "CONFIRMAR KM":
    #     mensagem_extra = " - Preciso que me envie uma foto do Hodômetro desse veiculo por gentileza, não saiu na checklist e preciso anexar pra seguir o processo!!."
    # elif tratativa == "CHECKLIST EM BRANCO":
    #      mensagem_extra = " - Refazer o checklist, pois ficou em branco, precisamos que refaça para acelerar o processo e não impactar no pagamento do checklist e da diária do veiculo!."
    # elif tratativa == "COBRAR FORNECEDOR":
    #     mensagem_extra = " - Faça a checklist deste veiculo por gentileza, no portal do VEX ou da MOVIDA, é importante finalizar o mais rápido possível para não impactar nos pagamentos das diárias e dos checklists!."
    # else:
    #     mensagem_extra = " - Faça o checklist."


    msg_veiculo = f" "
    corpo_base = (
               "Olá!!! Sou o Diogo da Movida, td bem?.\n\n"
                "Poderia por favor, confirmar se as placas abaixo, estão em sua oficina? \n\n"
                "Se sim, qual a data de entrada? \n\n"
                "O checkist  VEX já foi realizado? Se ainda não, poderia por favor realizar?\n\n"
                f"{placa} - {modelo}"

    )
            # "Por favor, finalizar os checklists na plataforma VEX até as 17 horas, para não ocasionar impacto nos pagamentos!!.\n\n"
            #     "Importante verificar se o Checklist foi finalizado ou o KM do veículo não está em branco.\n\n"
            #     f"{placa} - {modelo} - {sla} dia(s).{mensagem_extra}"

            # "Olá!!! Sou o Diogo da Movida, td bem?.\n\n"
            #     "Poderia por favor, confirmar se as placas abaixo, estão em sua oficina? \n\n"
            #     "Se sim, qual a data de entrada? \n\n"
            #     "O checkist  VEX já foi realizado? Se ainda não, poderia por favor realizar?\n\n"
            #     f"{placa} - {modelo}"


    if telefone not in mensagens_por_numero:
        mensagens_por_numero[telefone] = f"{corpo_base}\n{msg_veiculo}"
    else:
        mensagens_por_numero[telefone] += f"\n{msg_veiculo}"

# --- 2. CONFIGURAÇÃO DO SELENIUM ---
service = Service(ChromeDriverManager().install())
options = webdriver.ChromeOptions()


driver = webdriver.Chrome(service=service, options=options)
driver.get('https://web.whatsapp.com/')

print("Aguardando login pelo QR Code...")
wait = WebDriverWait(driver, 100)
wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')))
print("Login efetuado!")

# --- 3. ENVIO DAS MENSAGENS ---
for telefone, mensagem in mensagens_por_numero.items():
    try:
        link = f'https://web.whatsapp.com/send?phone={telefone}&text={quote(mensagem)}'
        driver.get(link)

        
        campo_texto = wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]')))
        
        sleep(2) 

        
        campo_texto.send_keys(Keys.ENTER)
        
        print(f"Mensagem enviada com sucesso para: {telefone}")
        
        
        sleep(3) 

    except Exception as e:
        print(f'Erro ao processar envio para {telefone}:')
        with open('erros.csv', 'a', newline='', encoding='utf-8') as arquivo:
            arquivo.write(f'{telefone},{str(e)}{os.linesep}')

print("Processo finalizado.")
driver.quit()