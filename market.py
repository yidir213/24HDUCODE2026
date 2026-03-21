import requests

# --- CONFIGURATION ---
USERNAME = "sudo-win" 
PASSWORD = "m79JCCsNtGUhfnpfmcXR" 
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"

URL_AUTH = "http://37.187.156.222:8081/realms/24hcode/protocol/openid-connect/token"
URL_API = "http://37.187.156.222:8080"

ID_OFFRE_CIBLE = "0a9723a8-c1d2-47e7-87e9-54aee6386d22" # L'offre à 1 crédit !

def get_token():
    payload = {'client_id': 'vaissals-backend', 'username': USERNAME, 'password': PASSWORD, 'grant_type': 'password'}
    response = requests.post(URL_AUTH, data=payload, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    return response.json()['access_token'] if response.status_code == 200 else None

# --- EXECUTION ---
token = get_token()
if token:
    headers_get = {'Authorization': f'Bearer {token}'}
    headers_post = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}

    print("🛒 Tentative d'achat de l'offre en or à 1 crédit...")
    
    # ÉTAPE 1 : Acheter l'offre
    # Attention, c'est un GET sur l'ID de l'offre pour acheter selon la doc OAS
    url_achat = f"{URL_API}/market/offres/{ID_OFFRE_CIBLE}"
    resp_achat = requests.get(url_achat, headers=headers_get)
    
    # 201 Created = Achat réussi selon la doc
    if resp_achat.status_code == 201 or resp_achat.status_code == 200:
        print("✅ Achat réussi ! Le module est à nous !")
        
        # Le serveur a transféré l'objet (un module de construction) dans notre inventaire.
        # On va maintenant récupérer la liste de nos modules pour trouver son ID.
        print("\n🔍 Recherche du module dans notre inventaire...")
        resp_modules = requests.get(f"{URL_API}/equipes/{TEAM_ID}/modules", headers=headers_get)
        
        if resp_modules.status_code == 200:
            modules = resp_modules.json()
            if len(modules) > 0:
                mon_module_id = modules[0]['id']
                print(f"✅ Module trouvé : ID={mon_module_id}")
                
                # ÉTAPE 2 : Mettre en vente (OPA hostile pour les 4 points !)
                print("\n📈 Mise en vente du module pour 9999 crédits...")
                payload_vente = {
                    "idObjet": mon_module_id,
                    "prix": 9999,
                    "publique": True,
                    "typeObjet": "MODULE"
                }
                resp_vente = requests.post(f"{URL_API}/market/offres", headers=headers_post, json=payload_vente)
                
                if resp_vente.status_code == 200:
                    print("🎉 VICTOIRE ! OFFRE CRÉÉE AVEC SUCCÈS ! Les 4 points sont sécurisés !")
                else:
                    print("❌ Erreur lors de la mise en vente :", resp_vente.text)
            else:
                print("❌ Bizarre, le module n'est pas dans l'inventaire.")
        else:
            print("❌ Impossible de lire l'inventaire des modules :", resp_modules.text)
    else:
        print("❌ Échec de l'achat (peut-être que quelqu'un l'a acheté avant nous) :", resp_achat.text)