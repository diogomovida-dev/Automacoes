# Cabeçalho
# Desenvolvedor: Eduardo neves | Analista de Desmobilização PL
# Conceito: Abrir as O.S de Desativação Operacional para agilizar uma parte do processo de cobrança


import os
import openpyxl
from time import sleep
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from dotenv import load_dotenv
from datetime import datetime
from selenium.webdriver.common.action_chains import ActionChains

load_dotenv()
# --- Credenciais e Constantes ---
LOGIN_URL = os.getenv("LOGIN_URL")
Vetor_username = os.getenv("Vetor_username")
PASSWORD = os.getenv("PASSWORD")
EXCEL_FILE = os.getenv("EXCEL_FILE")
IFRAME_LOCATOR = (By.ID, "app")
 

def clicar_elemento(driver, wait, locator, descricao, timeout=20):
    """Função robusta para clicar em um elemento."""
    try:
        elemento = wait.until(EC.element_to_be_clickable(locator))
        elemento.click()
        print(f"✅ Clicado em: '{descricao}'")
        sleep(1.5) 
        return True
    except Exception as e:
        print(f"❌ Falha ao clicar em '{descricao}' (Locator: {locator}): {e}")
        try:
            print("⚠️  Tentando clique alternativo via JavaScript...")
            elemento = wait.until(EC.presence_of_element_located(locator))
            driver.execute_script("arguments[0].click();", elemento)
            print(f"✅ Clicado (via JS) em: '{descricao}'")
            sleep(1.5)
            return True
        except Exception as e_js:
            print(f"❌ Falha no clique via JavaScript também: {e_js}")
            driver.save_screenshot(f"erro_clique_{descricao.replace(' ', '_')}.png")
            return False

def preencher_campo(driver, wait, locator, texto, descricao, timeout=20):
    """Função robusta para preencher um campo."""
    try:
        elemento = wait.until(EC.visibility_of_element_located(locator))
        elemento.clear()
        elemento.send_keys(texto)
        print(f"✅ Preenchido '{descricao}' com '{texto}'")
        sleep(0.5)
        return True
    except Exception as e:
        print(f"❌ Falha ao preencher '{descricao}' (Locator: {locator}): {e}")
        driver.save_screenshot(f"erro_preenchimento_{descricao.replace(' ', '_')}.png")
        return False

def selecionar_opcao_dropdown(driver, wait, locator, texto_visivel, descricao, timeout=20):
    """Função robusta para selecionar uma opção em um dropdown."""
    try:
        select_element = wait.until(EC.element_to_be_clickable(locator))
        select_obj = Select(select_element)
        select_obj.select_by_visible_text(texto_visivel)
        print(f"✅ Selecionado '{texto_visivel}' em '{descricao}'")
        return True
    except Exception as e:
        print(f"❌ Falha ao selecionar em '{descricao}' (Locator: {locator}): {e}")
        driver.save_screenshot(f"erro_selecao_{descricao.replace(' ', '_')}.png")
        return False

def login_vetor(driver, wait, Vetor_username, password):
    """Realiza o login no site Vetor com 5 min para CAPTCHA."""
    try:
        print("Iniciando o processo de login...")
        driver.get(LOGIN_URL)
        preencher_campo(driver, wait, (By.NAME, "logon"), Vetor_username, "Campo 'Usuário'")
        preencher_campo(driver, wait, (By.NAME, "senha"), password, "Campo 'Senha'")
        
        # Clica no botão invisível/login
        clicar_elemento(driver, wait, (By.ID, "invisible"), "Botão 'Login'")
        
        print("\n--- ⏳ PAUSA PARA AÇÃO HUMANA (5 MINUTOS) ---")
        print("--- Por favor, resolva o reCAPTCHA e o 2FA manualmente agora ---")
        
        # Cria um wait temporário de 300 segundos (5 minutos) apenas para esta etapa
        wait_captcha = WebDriverWait(driver, 300)
        
        # O robô vai ficar vigiando até o menu aparecer ou o tempo acabar
        wait_captcha.until(EC.presence_of_element_located((By.XPATH, "//a[@title='Exibir Menu do Aplicativo']")))
        
        print("✅ Login e CAPTCHA validados com sucesso!")
        return True
        
    except Exception as e:
        print(f"❌ Erro crítico ou tempo esgotado no login: {e}")
        return False

def main():
    """Função principal que executa a automação."""
    driver = webdriver.Chrome()
    driver.maximize_window()
    wait = WebDriverWait(driver, 30)

    if not login_vetor(driver, wait, Vetor_username, PASSWORD):
        driver.quit()
        return
    
    # Navegação inicial para a tela de busca
    print("\nNavegando para 'Lista de Ordens de Serviço'...")
    clicar_elemento(driver, wait, (By.XPATH, "//a[@title='Exibir Menu do Aplicativo']"), "Menu Principal")
    preencher_campo(driver, wait, (By.ID, "buscarMenuTxt"), "Lista de Ordens de Serviço", "Campo de Pesquisa do Menu")
    clicar_elemento(driver, wait, (By.LINK_TEXT, "Lista de Ordens de Serviço"), "Item de Menu 'Lista de Ordens de Serviço'")
    
    # Entra no Iframe pela primeira vez
    try:
        print("Aguardando e mudando para o iframe principal 'app'...")
        wait.until(EC.frame_to_be_available_and_switch_to_it(IFRAME_LOCATOR))
        print("✅ Foco mudado para o iframe principal com sucesso.")
    except Exception as e:
        print(f"❌ Não foi possível mudar o foco para o iframe principal. Encerrando. Erro: {e}")
        driver.quit()
        return
    
    try:
        workbook = openpyxl.load_workbook(EXCEL_FILE)
        sheet = workbook.active
    except FileNotFoundError:
        print(f"Erro: O arquivo '{EXCEL_FILE}' não foi encontrado.")
        driver.quit()
        return

    print("\nIniciando a automação de abertura de OS...")
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            print("\nCélula de placa vazia encontrada. Finalizando a automação.")
            break 
        
        placa = str(row[0]).strip()
        print(f"\n- - - - - - - - - - - - - - - - - -")
        print(f"🔍 Processando a placa: {placa}")
        print(f"- - - - - - - - - - - - - - - - - -")

        try:
            preencher_campo(driver, wait, (By.ID, "Placa"), placa, "Campo 'Placa'")
            selecionar_opcao_dropdown(driver, wait, (By.ID, "F018_TipoID"), "DESMOBILIZAÇÃO", "Dropdown 'Tipo de O.S'")
            clicar_elemento(driver, wait, (By.XPATH, "//button[text()='OK']"), "Botão 'OK' de busca")
            
            if not clicar_elemento(driver, wait, (By.XPATH, "//a[contains(text(), 'Alterar')]"), "Link 'Alterar' da OS"):
                raise Exception("Link Alterar não encontrado") 

            if not clicar_elemento(driver, wait, (By.ID, "OSComplementar"), "Botão 'Criar OS Complementar'"):
                raise Exception("Botão 'Criar OS Complementar' não foi clicado")
            
            wait.until(EC.element_to_be_clickable((By.NAME, "F018_TipoID")))
            if not selecionar_opcao_dropdown(driver, wait, (By.NAME, "F018_TipoID"), "DESATIVAÇÃO OPERACIONAL", "Dropdown 'Motivo O.S'"):
                raise Exception("Dropdown 'Motivo O.S' não foi selecionado")
            
            print("Iniciando sequência de preenchimento por teclado via ActionChains...")
            sleep(1.5)

            data_hora_atual = datetime.now().strftime('%d/%m/%Y 06:00')
            actions = ActionChains(driver)
            
            (actions.send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.ENTER).pause(0.5)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.ENTER).pause(0.5)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(data_hora_atual).pause(0.5)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys(Keys.TAB).pause(0.2)
             .send_keys("21314559000166").pause(2)
             .send_keys(Keys.ARROW_DOWN).pause(0.5)
             .send_keys(Keys.ENTER).pause(0.5)
             .perform())
            
            print("Sequência de teclado enviada. Clicando em 'Abrir OS'...")

            if not clicar_elemento(driver, wait, (By.ID, "OK"), "Botão 'Abrir O.S'"):
                raise Exception("Não foi possível clicar em 'Abrir O.S'")

            try:
                print("Aguardando possível pop-up de confirmação...")
                sleep(2)
                alert = driver.switch_to.alert
                print(f"Alerta encontrado com texto: {alert.text}")
                alert.accept()
                print("✅ Alerta de confirmação aceito.")
            except Exception as e:
                print("ℹ️ Nenhum pop-up de confirmação detectado.")
                pass
            
            print(f"✅ Automação para a placa {placa} concluída com sucesso!")
            
        except Exception as e:
            print(f"❌ Ocorreu um erro no fluxo da placa {placa}: {e}")
            driver.save_screenshot(f"erro_placa_{placa}.png")
        
        finally:
            print("--------------------------------------")
            print("Resetando para a próxima placa...")
            try: 
                # 1. Sai de qualquer iframe para acessar o menu principal
                driver.switch_to.default_content()
                
                # 2. Navega de volta para a tela de busca via UI
                print("Navegando de volta para 'Lista de Ordens de Serviço'...")
                clicar_elemento(driver, wait, (By.XPATH, "//a[@title='Exibir Menu do Aplicativo']"), "Menu Principal (Reset)")
                preencher_campo(driver, wait, (By.ID, "buscarMenuTxt"), "Lista de Ordens de Serviço", "Campo de Pesquisa do Menu (Reset)")
                clicar_elemento(driver, wait, (By.LINK_TEXT, "Lista de Ordens de Serviço"), "Item de Menu 'Lista de Ordens de Serviço' (Reset)")
                
                # 3. Entra novamente no iframe principal para a próxima iteração do loop
                wait.until(EC.frame_to_be_available_and_switch_to_it(IFRAME_LOCATOR))
                print("✅ Página de busca recarregada e pronta para a próxima placa.")

            except Exception as e_reset:
                print(f"⛔ Falha crítica ao tentar resetar para a próxima placa. Encerrando. Erro: {e_reset}")
        

    print("\nProcessamento de todas as placas finalizado.")
    driver.quit()

if __name__ == "__main__":
    main()
