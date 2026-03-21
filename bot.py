import requests

USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"

URL_AUTH = "http://37.187.156.222:8081/realms/24hcode/protocol/openid-connect/token"
URL_API = "http://37.187.156.222:8080"

# 1. Fonction pour récupérer le Token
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
        return response.json()['access_token']
    else:
        print("Erreur d'authentification :", response.text)
        return None

# 2. Fonction pour voir tes vaisseaux
def get_mes_vaisseaux(token):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseaux"
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        vaisseaux = response.json()
        for v in vaisseaux:
            print(f"Vaisseau: {v.get('nom')} | ID: {v.get('idVaisseau')} | Pos: ({v.get('positionX')}, {v.get('positionY')})")
        return vaisseaux
    else:
        print("Erreur lors de la récupération des vaisseaux :", response.text)
        return None

# --- EXECUTION DU SCRIPT ---
token = get_token()
if token:
    mes_vaisseaux = get_mes_vaisseaux(token)