import psycopg2
import smtplib, ssl
import secrets
import string
import bcrypt
import time
from email.utils import formataddr
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone

letters = string.ascii_letters
digits = string.digits
special_chars = string.punctuation
# special_chars = special_chars.replace('"', "").replace("`", "").replace("'", "").replace("+", "").replace(",", "").replace(":", "").replace(";", "")
alphabet = letters + digits
pwd_length = 8

# Configurar o servidor de email
smtp_server = "email.ms.gov.br"
smtp_port = 587
smtp_username = "eleicao@defensoria.ms.def.br"
smtp_password = "Senh@evoto@123"


# 1. Conecte-se ao banco de dados e extraia as informações necessárias
conn = psycopg2.connect(
    host="10.2.13.145",
    #host="10.37.1.146",
    database="evoto",
    port="5432",
    user="postgres",
    password="dev@2021@dpge"
    #password="postgres"
)

data = datetime.now(timezone.utc)
cursor = conn.cursor()

cursor.execute(" SELECT id, strlogin, strnome, strcpf, stremail FROM tbldefensores WHERE boolemailenviado = FALSE ")
result = cursor.fetchall()

lista_comissao = ['janei', 'paulod', 'mariar']

# Iterar sobre os usuários e enviar o email
for id, strlogin, strnome, strcpf, stremail in result:

    passwd = ''
    for i in range(pwd_length):
        passwd += ''.join(secrets.choice(alphabet))
    hashed = bcrypt.hashpw(passwd.encode('utf-8'), bcrypt.gensalt(10))
    hashed_txt = str(hashed, 'utf-8')

    # cadastro login da tabela extraído do folha (tbldefensores) na tabela de usuários e especifica perfil comissão
    if strlogin in lista_comissao:
        sql_into_query = """ INSERT INTO tblusuarios (strnome, strusuario, strsenha, stremail, strcelular, intidperfil, intcadastradoid, intalteradoid, boolativo, strsecret, booldadosiniciaisalterados, "createdAt", "updatedAt") VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id """
        record_to_insert = (strnome, strlogin, hashed_txt, stremail, '', 2, 'defensoria', '', True, 'NA', True, data, data)
        cursor.execute(sql_into_query, record_to_insert)
        conn.commit()
    else:
        sql_into_query = """ INSERT INTO tblusuarios (strnome, strusuario, strsenha, stremail, strcelular, intidperfil, intcadastradoid, intalteradoid, boolativo, strsecret, booldadosiniciaisalterados, "createdAt", "updatedAt") VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id """
        record_to_insert = (strnome, strlogin, hashed_txt, stremail, '', 3, 'defensoria', '', True, 'NA', True, data, data)
        cursor.execute(sql_into_query, record_to_insert)
        conn.commit()

    # Configurar a mensagem de email
    message = MIMEMultipart()
    message["From"] = formataddr(('[DPGE/MS] Eleições', smtp_username))
    message["To"] = stremail
    message["Subject"] = "Credenciais de Acesso"

    html = f"""\
        <!DOCTYPE html>
        <html>
           <head>
              <meta content="text/html; charset=utf-8" http-equiv="Content-Type"/>
              <meta content="width=device-width" name="viewport"/>
              <meta content="IE=edge" http-equiv="X-UA-Compatible"/>
              <link href="https://fonts.googleapis.com/css?family=Poppins" rel="stylesheet" type="text/css">
              <link href="https://stackpath.bootstrapcdn.com/font-awesome/4.7.0/css/font-awesome.min.css" rel="stylesheet" type="text/css">
           </head>
        
           <body style="margin: 0 !important; padding: 0 !important; background-color: #eee; font-family: 'Poppins', Arial, Helvetica, sans-serif;">
              <div style="width: 100%  !important; padding-top: 10px !important; padding-bottom: 20px !important; height: auto; background-color: #eee;">
                 <div style="display: block; width: 600px !important; position: relative; margin: auto;">
                   <table style="display: block; width: 600px !important; height: auto; margin: 0; padding: 0; border: none; border-collapse: inherit; border-spacing: 0; border-color: inherit; vertical-align: inherit; text-align: left; font-weight: inherit; -webkit-border-horizontal-spacing: 0; -webkit-border-vertical-spacing: 0;">
                     <thead style="display: block; width: 600px !important; height: auto; margin: 0; padding: 0; border: none; border-collapse: inherit; border-spacing: 0; border-color: inherit; vertical-align: inherit; text-align: left; font-weight: inherit; -webkit-border-horizontal-spacing: 0; -webkit-border-vertical-spacing: 0; min-width: 100% !important; height: 92px !important;">
                       <tr>
                          <td style="padding:0px !important;"><img src="https://www.defensoria.ms.def.br/images/arquivos-dev/votodigital/topo.png" saveddisplaymode="block" style="min-width: 100% !important; height: 92px !important;"></td>
                       </tr>
                     </thead>
                    <tr style="background-color: white !important; display: block; width: 600px !important; height: auto; margin: 0; padding: 0; border: none; border-collapse: inherit; border-spacing: 0; border-color: inherit; vertical-align: inherit; text-align: left; font-weight: inherit; -webkit-border-horizontal-spacing: 0; -webkit-border-vertical-spacing: 0;">
                       <td style="display: inline;">
                        <div style="position: relative; min-height: 100px !important; width: 90%; padding: 10px 25px 10px 25px !important; height: auto;">
                          <div style="float: left; height: auto;">
                              <div style="height:5px; margin-right: 85%; border-top: 4px solid #008C28; margin-bottom: 2px !important;"></div>
                              <span style="font-size: 26px !important; color: #071D41; text-transform: uppercase; line-height: .9;">                             
                                <strong>Credenciais de Acesso</strong>
                              </span>
                          </div>
                          <div style="float: right; height: auto;">
                            <img src="https://www.defensoria.ms.def.br/images/arquivos-dev/votodigital/logo_mail.png" saveddisplaymode="block" alt="Logo Defensoria" style="text-decoration: none; -ms-interpolation-mode: bicubic; border: 0; height: auto; width: 100px; display: block;" width="147">
                          </div>
                        </div>
                        <div style="position: relative; min-height: 100px !important; width: 90%; padding: 10px 25px 10px 25px !important; height: auto; text-align: justify;">
                            <span style="color: #4e5264; font-size: 16px !important;">
                                Olá, <strong>{strnome}</strong>.
                                <br/><br/>Seu cadastro foi feito com sucesso!  Suas credenciais de acesso estão abaixo!
                                <br/><br/><strong>Login: </strong>{strlogin}
                                <br/><br/><strong>Senha: </strong>{passwd}
                            </span>
                            <span style="color: #4e5264; font-size: 16px !important;">                            
                                <br/><br/><br/>O sistema de votação ficará disponível no dia <strong>20 de julho de 2023</strong>, com início da votação às <strong>13h00min</strong> e encerramento às <strong>17h00min</strong>.
                                <!-- <br/><br/><br/>Vídeo tutorial: <a href="https://www.defensoria.ms.def.br/images/repositorio-dpgems/tutoriais/manual-evoto-dpems.mp4">Como realizar a votação virtual</a> -->
                                <br/><br/><br/>Acesse o sistema: <a href="https://eleicao.defensoria.ms.def.br">Voto Digital DPGE/MS</a><br/><br/>
                            </span>
                        </div>
                        <div style="position: relative; min-height: 100px !important; width: 90%; padding: 10px 25px 10px 25px !important; height: auto;">
                          <div style="position: relative; width: 97%; background-color: #EEEEEE; padding: 10px !important; height: auto; padding-bottom: 40px !important;">
                            <div style="text-align: right;">
                              <span style="font-size: 12px !important; color: #424242; display:block; margin-bottom: 8px !important;">Defensoria Pública Geral do Estado de Mato Grosso do Sul</span>
                              <span style="font-size: 12px !important; color: #424242; display:block; margin-bottom: 8px !important;">Av. Desembargador José Nunes da Cunha, s/nº - Bloco IV – 1º Andar - Parque dos Poderes “Governador Pedro Pedrossian”</span>
                              <span style="font-size: 12px !important; color: #424242; display:block; margin-bottom: 8px !important;">Telefone: (67)3318-2500</span>                              
                            </div>
                          </div>
                        </div>
                      </td>
                    </tr>
                    <tfoot style="min-width: 100% !important; height: 92px !important;">
                      <tr style="display: block; width: 600px !important; height: auto; margin: 0; padding: 0; border: none; border-collapse: inherit; border-spacing: 0; border-color: inherit; vertical-align: inherit; text-align: left; font-weight: inherit; -webkit-border-horizontal-spacing: 0; -webkit-border-vertical-spacing: 0;">
                        <td style="padding:0px !important;"><img src="https://www.defensoria.ms.def.br/images/arquivos-dev/votodigital/rodape.png" saveddisplaymode="block" style="min-width: 100% !important; height: 92px !important;"></td>
                      </tr>
                    </tfoot>
                   </table>
                 </div>
              </div>
           </body>
        </html>    
    """
    message.attach(MIMEText(html, "html"))

    # Enviar o email
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.sendmail(smtp_username, stremail, message.as_string())

    sql_update = """ UPDATE tbldefensores SET boolemailenviado = TRUE  WHERE id = %s"""
    cursor.execute(sql_update, [id])
    conn.commit()

    print("Enviando email para " + strnome)
    time.sleep(2)

# Fechar a conexão com o banco de dados
cursor.close()
conn.close()
