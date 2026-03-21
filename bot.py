import requests
import json

USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"
ACCESS_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJvVW1FanpodjRMUXZETTJNZTBFcldxeFItUFQwR3lKN3p6bGFUeW1ROEY4In0.eyJleHAiOjE3NzQxMTcwNzAsImlhdCI6MTc3NDExMzQ3MCwianRpIjoib25ydHJvOjhjMTk2MmQ2LTgyMzktZWRkMC1jZDczLTUxY2RjNWIxZTQ5YyIsImlzcyI6Imh0dHA6Ly8zNy4xODcuMTU2LjIyMjo4MDgxL3JlYWxtcy8yNGhjb2RlIiwiYXVkIjoiYWNjb3VudCIsInN1YiI6IjQwOWU0NzJhLTYxNDktNDZjYS1hNDNmLThhNDYzYmY3ZjE0NiIsInR5cCI6IkJlYXJlciIsImF6cCI6InZhaXNzYWxzLWJhY2tlbmQiLCJzaWQiOiJfc0pDYTE1N0d3d0ZEYzRRM1ZjeDlrR1IiLCJhY3IiOiIxIiwiYWxsb3dlZC1vcmlnaW5zIjpbImh0dHA6Ly8zNy4xODcuMTU2LjIyMjo5MjAwIiwiaHR0cDovLzM3LjE4Ny4xNTYuMjIyOjkxMDAiLCJodHRwOi8vbG9jYWxob3N0OjQyMDAiXSwicmVhbG1fYWNjZXNzIjp7InJvbGVzIjpbIm9mZmxpbmVfYWNjZXNzIiwidW1hX2F1dGhvcml6YXRpb24iLCJkZWZhdWx0LXJvbGVzLTI0aGNvZGUiLCJ1c2VyIl19LCJyZXNvdXJjZV9hY2Nlc3MiOnsiYWNjb3VudCI6eyJyb2xlcyI6WyJtYW5hZ2UtYWNjb3VudCIsIm1hbmFnZS1hY2NvdW50LWxpbmtzIiwidmlldy1wcm9maWxlIl19fSwic2NvcGUiOiJwcm9maWxlIGVtYWlsIiwiZW1haWxfdmVyaWZpZWQiOnRydWUsInRlYW1faWQiOiJiNjkwYjI1Ni0zMjljLTRlOTEtOTA1ZC1iN2UwZmNiZDgwMWMiLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiJzdWRvLXdpbiJ9.ML8CLMHSWPHkRA3_6cs1nWNbLqbfOJu-KZLH8wIsYh2oqmX1a2OPXgk1D38vngqGw19VMr_5jaToFdEB99Bmuq1gLTVm8mQzKW-oEwaMtKDvGgii7Tbz7jdkG7wg13VWKzdvF96QyJeT9lRVefJVEu5X-dI-rGW8OKgPsqH0byvylpMiqMPtCSx05MCneMyFdm-W-MXNymlYddr7onLUdESXKPdji7hv-Wceyvgo1tAh2MtWvXzDrxhX2y0YOmieAYLU7RZ9QxhG-5MRXR87ZNBvcoLII_C11XYBcNP3B6gooflO2XVOyQ6M3jWT3lhFItTX7HlzQZuAORP2lKTwLQ"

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

def get_info_equipe(token):
    url = f"{URL_API}/equipes/{TEAM_ID}"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        #print("Response complète:", json.dumps(response.json(), indent=2))
        return response.json()
    else:
        #print("Erreur:", response.status_code)
        #print("Response complète:", response.text)
        return None

def get_planetes_minerais(token):
    info_equipe = get_info_equipe(token)
    planetes = info_equipe['planetes']
    planetes_min = []
    for plan in planetes:
        if plan['mineraiDisponible'] != 0:
            planetes_min.append(plan)
    coord_plan_av_min = []
    for plan in planetes_min:
        coord_plan_av_min.append((plan['coord_x'],plan['coord_y']))
    return coord_plan_av_min

def get_info_all_equipe(token):
    url = f"{URL_API}/equipes"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))
        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_market(token):
    url = f"{URL_API}/market/offres"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    print(response.status_code)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))

        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_market_achat(token, id_offre):
    url = f"{URL_API}/market/offres/{id_offre}"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    print(response.status_code)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))

        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_regles(token):
    url = f"{URL_API}/regles/parametrage"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    print(response.status_code)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))

        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_plans_equipe(token):
    url = f"{URL_API}/equipes/{TEAM_ID}/plans"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    print(response.status_code)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))

        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_plans_modules(token):
    url = f"{URL_API}/equipes/{TEAM_ID}/modules"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.get(url, headers=headers)
    print(response.status_code)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))

        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_build_vaisseau(token, id_type_vaisseau, id_planete):
    url = f"{URL_API}/equipes/{TEAM_ID}/vaisseau/construire"
    headers = {'Authorization': f'Bearer {token}'}
    body = {
        "nom": "Sudo Liprane",
        "idTypeVaisseau": id_type_vaisseau,
        "idPlanete": id_planete
    }

    response = requests.post(url, headers=headers, json=body)
    print(response.status_code)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))

        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_put_module(token, id_module, id_planete):
    url = f"{URL_API}/equipes/{TEAM_ID}/module/{id_module}/poser"
    headers = {'Authorization': f'Bearer {token}'}
    body = {
        "idModule": id_module,
        "idPlanete": id_planete
    }

    response = requests.put(url, headers=headers, json=body)
    print(response.status_code)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))

        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None


id_planet_base = "9f62cbf6-46ed-44a0-a596-71c6c42c553b"
id_type_cargLeg = "7833d68a-67dc-4ba5-990f-f8c44980ee8d"
id_type_chassLou = "d9c8e5b0-8a1e-4c3b-9f2c-5f7e8a9c6d4f"

id_offre_plan_cargLeg = '5c1d55bd-ed79-4544-9cd2-a96e05b84c95'
id_offre_plan_chassLou = '9b906b22-6680-49f0-805a-d1a95761f6d4'
id_offre_plan_cargLou = 'd0e03c86-1d75-46d4-8483-84def4522b07'
id_offre_modal_constr_avan = 'dddda83c-fdce-4b96-9424-46041b5b1770'


id_planet_build_chassLou = '83b2d90d-d8b2-418f-83be-94ab4b68d333'


# --- EXECUTION ---
token = ACCESS_TOKEN
if token:
    #mes_vaisseaux = get_mes_vaisseaux(token)
    #get_info_equipe(token)
    print(get_planetes_minerais(token))
    #get_plans_equipe(token)
    #get_build_vaisseau(token, id_type_chassLou, id_planet_build_chassLou)
    #get_market(token)
    #get_market_achat(token, id_offre_plan_cargLou)
    #get_put_module(token, 'a29e57e8-b515-4c02-9bf6-c2f59a16bff5' ,id_planet_build_chassLou)