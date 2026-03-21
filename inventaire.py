import api
import requests

URL_API = "http://37.187.156.222:8080"
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"

token = api.get_token()
headers = {'Authorization': f'Bearer {token}'}

print("🔎 --- SCAN COMPLET DE L'ÉQUIPE SUDO WIN --- 🔎\n")

response = requests.get(f"{URL_API}/equipes/{TEAM_ID}", headers=headers)

if response.status_code == 200:
    data = response.json()
    
    # 1. LES RESSOURCES (Crédits & Points)
    print("💰 RESSOURCES :")
    for r in data.get('ressources', []):
        nom = r.get('ressource', {}).get('nom', 'Inconnu')
        qte = r.get('quantite', 0)
        print(f"  - {nom} : {qte}")
        
    # 2. LES VAISSEAUX
    print("\n🚀 VAISSEAUX :")
    for v in data.get('vaisseaux', []):
        pos_x = v.get('positionX', '?')
        pos_y = v.get('positionY', '?')
        print(f"  - {v.get('nom')} (ID: {v.get('id')})")
        print(f"    Position: ({pos_x}, {pos_y}) | HP: {v.get('pointDeVie')} | Soute: {v.get('mineraiTransporte')}")
        
    # 3. LES PLANÈTES CONTRÔLÉES
    print("\n🌍 PLANÈTES CONTRÔLÉES :")
    planetes = data.get('planetes', [])
    if not planetes:
        print("  - Aucune planète")
    for p in planetes:
        print(f"  - {p.get('nom')} en ({p.get('positionX')}, {p.get('positionY')})")
        # On vérifie si le bouclier n'est pas déjà posé ici !
        mods_planete = p.get('modules', [])
        if mods_planete:
            print("    Modules installés dessus :")
            for mp in mods_planete:
                print(f"      -> {mp.get('paramModule', {}).get('typeModule')} (ID: {mp.get('id')})")
        
    # 4. L'INVENTAIRE DES MODULES (Ce qui n'est pas encore installé)
    print("\n📦 MODULES DANS LE STOCK (Non installés) :")
    modules = data.get('modules', [])
    if not modules:
        print("  - 📭 L'inventaire de modules est VIDE.")
    else:
        for m in modules:
            type_mod = m.get('paramModule', {}).get('typeModule', 'Inconnu')
            print(f"  - Type: {type_mod} | ID: {m.get('id')}")
            
else:
    print(f"❌ Erreur API : {response.status_code} - {response.text}")