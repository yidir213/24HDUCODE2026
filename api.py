import requests
import json

USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"
VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" # Chasseur 0

URL_AUTH = "http://37.187.156.222:8081/realms/24hcode/protocol/openid-connect/token"
URL_API = "http://37.187.156.222:8080"

def get_token():
    payload = {'client_id': 'vaissals-backend', 'username': USERNAME, 'password': PASSWORD, 'grant_type': 'password'}
    try:
        response = requests.post(URL_AUTH, data=payload, headers={'Content-Type': 'application/x-www-form-urlencoded'}, timeout=10)
        return response.json()['access_token'] if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Auth): {e}")
        return None

def get_vaisseau(token, vaisseau_id):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseaux/{vaisseau_id}"
    try:
        response = requests.get(url, headers={'Authorization': f'Bearer {token}'}, timeout=10)
        return response.json() if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Infos vaisseau): {e}")
        return None

def get_vaisseaux(token):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseaux"
    try:
        response = requests.get(url, headers={'Authorization': f'Bearer {token}'}, timeout=10)
        return response.json() if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Infos vaisseau): {e}")
        return None

def envoyer_ordre(token, vaisseau_id, action, x, y):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseaux/{vaisseau_id}/demander-action"
    payload = {"action": action, "coord_x": x, "coord_y": y}
    try:
        response = requests.post(url, headers={'Authorization': f'Bearer {token}'}, json=payload, timeout=10)
        try:
            donnees = response.json()
        except requests.exceptions.JSONDecodeError:
            donnees = response.text
        return response.status_code == 200, donnees
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Envoi d'ordre): {e}")
        return False, f"Erreur réseau: {e}"

def get_map(token, x_range, y_range):
    url = f"{URL_API}/monde/map"
    params = {
        'x_range': x_range,
        'y_range': y_range
    }
    try:
        response = requests.get(url, headers={'Authorization': f'Bearer {token}'}, params=params)
        return response.json() if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Infos vaisseau): {e}")
        return None

def get_plan(token):
    url = f"{URL_API}/equipes/{TEAM_ID}/plans"
    try:
        response = requests.get(url, headers={'Authorization': f'Bearer {token}'}, timeout=10)
        return response.json() if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Infos vaisseau): {e}")
        return None

def get_event(token):
    url = f"{URL_API}/events/global"
    try:
        response = requests.get(url, headers={'Authorization': f'Bearer {token}'}, timeout=10)
        return response.json() if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Infos vaisseau): {e}")
        return None

def get_teamevent(token):
    url = f"{URL_API}/events/teams/{TEAM_ID} "
    try:
        response = requests.get(url, headers={'Authorization': f'Bearer {token}'}, timeout=10)
        return response.json() if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur réseau (Infos vaisseau): {e}")
        return None

def get_info_equipe(token):
    url = f"{URL_API}/equipes/{TEAM_ID}"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))
        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None