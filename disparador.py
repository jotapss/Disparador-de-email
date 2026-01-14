import os
import base64
import time
import pandas as pd
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Configurações Globais
SCOPES = ['https://www.googleapis.com/auth/gmail.send']
ARQUIVO_DADOS = 'vagas.csv'
ARQUIVO_PDF = 'Currículo_Joao_Paulo_Souza.pdf'
TEMPLATE_TXT = 'template.txt'

def autenticar_gmail():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def carregar_template():
    with open(TEMPLATE_TXT, 'r', encoding='utf-8') as f:
        return f.read()

def criar_email(destinatario, empresa, vaga, template):
    message = MIMEMultipart()
    message['to'] = destinatario
    message['subject'] = f"Candidatura: {vaga} - João Paulo Souza"
    
    # Personaliza o texto do template
    corpo = template.format(nome_empresa=empresa, vaga=vaga)
    message.attach(MIMEText(corpo, 'plain'))

    # Anexo do PDF
    if os.path.exists(ARQUIVO_PDF):
        with open(ARQUIVO_PDF, "rb") as f:
            attach = MIMEApplication(f.read(), Name=ARQUIVO_PDF)
            attach['Content-Disposition'] = f'attachment; filename="{ARQUIVO_PDF}"'
            message.attach(attach)
    
    return {'raw': base64.urlsafe_b64encode(message.as_bytes()).decode()}

def executar_disparo():
    try:
        service = autenticar_gmail()
        template = carregar_template()
        df = pd.read_csv(ARQUIVO_DADOS, sep=';')

        print(f" Iniciando envio para {len(df)} contatos...")

        for _, linha in df.iterrows():
            print(f" Enviando para {linha['nome_empresa']}...")
            
            email = criar_email(linha['email'], linha['nome_empresa'], linha['vaga'], template)
            service.users().messages().send(userId="me", body=email).execute()
            
            time.sleep(2) # Delay de segurança
            
        print("\n Processo concluído com sucesso!")
    except Exception as e:
        print(f" Erro crítico: {e}")

if __name__ == '__main__':
    executar_disparo()