import requests

USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"
VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" # Chasseur 0

URL_AUTH = "http://37.187.156.222:8081/realms/24hcode/protocol/openid-connect/token"
URL_API = "http://37.187.156.222:8080"

def get_token():
    payload = {'client_id': 'vaissals-backend', 'username': USERNAME, 'password': PASSWORD, 'grant_type': 'password'}
    response = requests.post(URL_AUTH, data=payload, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    return response.json()['access_token'] if response.status_code == 200 else None

def get_vaisseau(token, vaisseau_id):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseaux/{vaisseau_id}"
    response = requests.get(url, headers={'Authorization': f'Bearer {token}'})
    return response.json() if response.status_code == 200 else None

def envoyer_ordre(token, vaisseau_id, action, x, y):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseaux/{vaisseau_id}/demander-action"
    payload = {"action": action, "coord_x": x, "coord_y": y}
    response = requests.post(url, headers={'Authorization': f'Bearer {token}'}, json=payload)
    
    # On sécurise la lecture : si le serveur renvoie 200 mais avec un corps vide, on ne plante pas !
    try:
        donnees = response.json()
    except requests.exceptions.JSONDecodeError:
        donnees = response.text # Récupère le texte brut si le JSON est invalide ou vide

    return response.status_code == 200, donnees

def get_map(token, x_range, y_range):
    url = f"{URL_API}/monde/map"
    params = {
        'x_range': x_range,
        'y_range': y_range
    }
    response = requests.get(url, headers={'Authorization': f'Bearer {token}'}, params=params)
    
    return response.json() if response.status_code == 200 else None
