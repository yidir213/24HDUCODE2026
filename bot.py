import requests
import json

USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"
ACCESS_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJvVW1FanpodjRMUXZETTJNZTBFcldxeFItUFQwR3lKN3p6bGFUeW1ROEY4In0.eyJleHAiOjE3NzQxNDYzMDksImlhdCI6MTc3NDE0MjcwOSwianRpIjoib25ydHJvOmE0MjFmYTg3LTc5YzQtNDgxZC1iNzVkLWY2NjdkNjcxYjJiNCIsImlzcyI6Imh0dHA6Ly8zNy4xODcuMTU2LjIyMjo4MDgxL3JlYWxtcy8yNGhjb2RlIiwiYXVkIjoiYWNjb3VudCIsInN1YiI6IjQwOWU0NzJhLTYxNDktNDZjYS1hNDNmLThhNDYzYmY3ZjE0NiIsInR5cCI6IkJlYXJlciIsImF6cCI6InZhaXNzYWxzLWJhY2tlbmQiLCJzaWQiOiJBaExta09Ud1ZkUlFYTjRXMFR0cWhreXIiLCJhY3IiOiIxIiwiYWxsb3dlZC1vcmlnaW5zIjpbImh0dHA6Ly8zNy4xODcuMTU2LjIyMjo5MjAwIiwiaHR0cDovLzM3LjE4Ny4xNTYuMjIyOjkxMDAiLCJodHRwOi8vbG9jYWxob3N0OjQyMDAiXSwicmVhbG1fYWNjZXNzIjp7InJvbGVzIjpbIm9mZmxpbmVfYWNjZXNzIiwidW1hX2F1dGhvcml6YXRpb24iLCJkZWZhdWx0LXJvbGVzLTI0aGNvZGUiLCJ1c2VyIl19LCJyZXNvdXJjZV9hY2Nlc3MiOnsiYWNjb3VudCI6eyJyb2xlcyI6WyJtYW5hZ2UtYWNjb3VudCIsIm1hbmFnZS1hY2NvdW50LWxpbmtzIiwidmlldy1wcm9maWxlIl19fSwic2NvcGUiOiJwcm9maWxlIGVtYWlsIiwiZW1haWxfdmVyaWZpZWQiOnRydWUsInRlYW1faWQiOiJiNjkwYjI1Ni0zMjljLTRlOTEtOTA1ZC1iN2UwZmNiZDgwMWMiLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiJzdWRvLXdpbiJ9.Uy4qEHQgLmqB6P0Mf_zOIihclD4YPHZh4EEZMk5bWRSSQmDq6xjwxuyHklIUKOXKlKrGYVF84Q0bQ-PUq2oeaYIDkKEWl7qmQQto3TUuNAqfommG3LTMCy-1BFR3H8AE3qP4lgyLtzVJxiXY5CELWFgEnLx856j0s7XVMnepE3z9WfZ-hixqUsMbuBfeHCyYFSyY25cqK2SvJzDuEariSlk0qn_VMfYGQANWU8x4r9O8mbrWKhOtpiC8odOhVKBfRlZBL_f_qyMefeGxv4zN6ytaUA7Qnk204RPTqODJZc4OPxQ54kI9ZRhBXr7gI-v2ceOoTcFD3l5_I3BAO27Y_Q"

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
        print("Response complète:", json.dumps(response.json(), indent=2))
        return response.json()
    else:
        #print("Erreur:", response.status_code)
        #print("Response complète:", response.text)
        return None
def get_info_pozClope(token):
    url = f"{URL_API}/equipes/8503fb81-528b-4b2d-8b1f-783bcc8bf6db"
    headers = {'Authorization': f'Bearer {token}'}
    print('cc1')
    response = requests.get(url, headers=headers)
    print(response)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))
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
        "nom": "Sudo Missile",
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

        return None
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_supp_module(token, id_module):
    url = f"{URL_API}/equipes/{TEAM_ID}/module/{id_module}/supprimer"
    headers = {'Authorization': f'Bearer {token}'}

    response = requests.delete(url, headers=headers)
    print(response.status_code)
    if response.status_code == 200:
        return None
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

def get_planet_id_from_coord(token, x, y):
    case = espionnage(token, x, y)[0]
    return case['planete']['identifiant']

def defendre_planete_1(token, x, y):
    id_planete = get_planet_id_from_coord(token, x, y)
    get_supp_module(token, id_module_def_1)
    get_supp_module(token, id_module_fort_1)
    get_put_module(token, id_module_def_1, id_planete)
    get_put_module(token, id_module_fort_1, id_planete)

def defendre_planete_2(token, x, y):
    id_planete = get_planet_id_from_coord(token, x, y)
    get_supp_module(token, id_module_def_2)
    get_supp_module(token, id_module_fort_2)
    get_put_module(token, id_module_def_2, id_planete)
    get_put_module(token, id_module_fort_2, id_planete)

def proteger_planete(token, x, y):
    id_planete = get_planet_id_from_coord(token, x, y)
    get_supp_module(token, id_module_gouv)
    get_put_module(token, id_module_gouv, id_planete)

def espionnage(token, coord_x, coord_y):
    url = f"{URL_API}/monde/map?x_range={coord_x},{coord_x}&y_range={coord_y},{coord_y}"
    headers = {'Authorization': f'Bearer {token}'}
    print(url)
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        print("Response complète:", json.dumps(response.json(), indent=2))
        return response.json()
    else:
        print("Erreur:", response.status_code)
        print("Response complète:", response.text)
        return None

    return


id_planet_base = "9f62cbf6-46ed-44a0-a596-71c6c42c553b"
id_type_cargLeg = "7833d68a-67dc-4ba5-990f-f8c44980ee8d"
id_type_chassLou = "d9c8e5b0-8a1e-4c3b-9f2c-5f7e8a9c6d4f"
id_type_cargLou = "ad34ee4a-42e6-4542-b1b4-232c040e927a"


id_offre_plan_cargLeg = '5c1d55bd-ed79-4544-9cd2-a96e05b84c95'
id_offre_plan_chassLou = '9b906b22-6680-49f0-805a-d1a95761f6d4'
id_offre_plan_cargLou = 'e15dc807-1f50-4711-a53d-f3945d333fa7'
id_offre_modal_constr_avan = 'dddda83c-fdce-4b96-9424-46041b5b1770'
id_offre_modal_recup_ress = '18054456-a9c7-44a6-936d-afaff92f12ab'


id_planet_build_chassLou = '2c463bde-30c4-4a03-9640-5b83e353f34b'

id_module_gouv = '6d98f508-cfd4-4f1c-9212-049a18f7f0d3'
id_module_gouv_2 = 'ebd44147-56c6-4572-92f6-ead4e6af1b33'
id_module_dech = 'bf6f0083-3379-4310-8808-28f971616abd'
id_module_constr_av = 'a29e57e8-b515-4c02-9bf6-c2f59a16bff5'
id_module_def_1 = 'a9f1b262-0030-443f-8bce-78dacae169a6'
id_module_def_2 = '0ef06ba7-2a83-4e78-886a-4f889a8f0a91'
id_module_fort_1 = '8376726b-bf28-4f94-b9b7-c8347b981e55'
id_module_fort_2 = 'f38fb6dd-a639-4a51-b62e-68f0e69388f8'


# --- EXECUTION ---
token = get_token()
if token:
    #mes_vaisseaux = get_mes_vaisseaux(token)
    #get_info_equipe(token)
    #get_info_pozClope(token)
    #get_info_all_equipe(token)
    #print(get_planetes_minerais(token))
    #get_plans_equipe(token)
    get_build_vaisseau(token, id_type_chassLou, get_planet_id_from_coord(token, 18,8))
    #espionnage(token, 37, 55)
    #print(get_planet_id_from_coord(token, 37, 55))
    #get_market(token)
    #get_market_achat(token, '938cb760-28e3-40c9-b88c-a08d69a3a502')
    #get_supp_module(token, id_module_dech)
    #get_put_module(token, id_module_dech, get_planet_id_from_coord(token, 16,10))
    #defendre_planete_1(token, 1, 33) #forteresse + defense planétaire
    #defendre_planete_2(token, 37, 7) #forteresse + defense planétaire
    #proteger_planete(token, 24, 15) #gouvernance planétaire