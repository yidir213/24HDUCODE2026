import requests

# --- CONFIGURATION ---
USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"

URL_AUTH = "http://37.187.156.222:8081/realms/24hcode/protocol/openid-connect/token"
URL_API = "http://37.187.156.222:8080"

def get_token():
    payload = {'client_id': 'vaissals-backend', 'username': USERNAME, 'password': PASSWORD, 'grant_type': 'password'}
    response = requests.post(URL_AUTH, data=payload, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    return response.json()['access_token'] if response.status_code == 200 else None

# --- EXECUTION ---
token = get_token()
if token:
    print("📡 Déploiement du scanner longue portée...")
    
   # On demande un carré de 18x18 maximum pour que le serveur accepte de nous donner les infos !
    url = f"{URL_API}/monde/map?x_range=5,22&y_range=0,17"
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        cases = response.json()
        print("\n🌍 --- CARTOGRAPHIE SPATIALE --- 🌍")
        
        for case in cases:
            # Si la case contient une planète
            if "planete" in case and case["planete"] is not None:
                p = case["planete"]
                proprio = case.get("proprietaire")
                
                nom_proprio = proprio.get("nom", "Aucun (Neutre)") if proprio else "Aucun (Neutre)"
                id_proprio = proprio.get("idEquipe") if proprio else None
                
                # On met en valeur TES planètes
                if id_proprio == TEAM_ID:
                    print(f"🏠 TA PLANÈTE : {p.get('nom')} | X={case['coord_x']}, Y={case['coord_y']}")
                else:
                    print(f"🪐 Planète : {p.get('nom')} | X={case['coord_x']}, Y={case['coord_y']} (Propriétaire: {nom_proprio})")
                
                print(f"   ⛏️ Minerai dispo : {p.get('mineraiDisponible')}")
                
                # Vérification des modules installés
                modules = p.get("modules", [])
                if modules:
                    print(f"   ⚙️ Modules présents : {len(modules)}")
                print("-" * 40)
    else:
        print("❌ Erreur du scanner :", response.text)