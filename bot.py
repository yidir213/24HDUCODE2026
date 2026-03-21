import requests
import json

USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"

URL_AUTH = "http://37.187.156.222:8081/realms/24hcode/protocol/openid-connect/token"
URL_API = "http://37.187.156.222:8080"

def get_token():
    payload = {
        'client_id': 'vaissals-backend',
        'username': USERNAME,
        'password': PASSWORD,
        'grant_type': 'password'
    }
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    
    response = requests.post(URL_AUTH, data=payload, headers=headers)
    if response.status_code == 200:
        print("Token récupéré avec succès !")
        print("Response complète:", json.dumps(response.json(), indent=2))
        return response.json()['access_token']
    else:
        print("Erreur d'authentification :", response.text)
        return None

def get_mes_vaisseaux(token):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseaux"
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))
        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

# --- EXECUTION ---
token = get_token()
if token:
    mes_vaisseaux = get_mes_vaisseaux(token)