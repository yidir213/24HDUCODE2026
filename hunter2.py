import api
import navigation
import time
import random

# --- CONFIGURATION ---
VAISSEAU_ID = "ccad5233-32ee-4506-b113-8fa455652781" # Mets l'ID du vaisseau tueur
TEAM_ID = "3954199d-a9d1-4e54-a9aa-4cc9a925c69b"

token = api.get_token()
print("☠️ ACTIVATION DU PROTOCOLE HUNTER-KILLER ☠️")

# Une petite fonction pour trouver l'ennemi le plus proche
# Une petite fonction pour trouver l'ennemi le plus proche
def trouver_ennemi_le_plus_proche(curr_x, curr_y, map_data):
    ennemis = []
    for case in map_data:
        v_autre = case.get('vaisseau')
        if v_autre and v_autre.get('pointDeVie', 0) > 0:
            
            ex, ey = case.get('coord_x'), case.get('coord_y')
            dist = abs(ex - curr_x) + abs(ey - curr_y)
            
            # 🛑 1er VERROU : Ne pas se cibler soi-même (Distance 0)
            if dist == 0:
                continue 
            
            # 🛡️ 2ème VERROU : Tir allié
            proprio = v_autre.get('proprietaire')
            proprio_id = None
            if isinstance(proprio, dict):
                proprio_id = proprio.get('idEquipe') or proprio.get('id')
            else:
                proprio_id = proprio
                
            if proprio_id == TEAM_ID:
                continue 
            
            # C'est un vrai ennemi !
            ennemis.append({'x': ex, 'y': ey, 'dist': dist, 'hp': v_autre.get('pointDeVie')})
    
    if ennemis:
        # On trie pour attaquer le plus proche en priorité
        ennemis.sort(key=lambda e: e['dist'])
        return ennemis[0]
    return None
# --- BOUCLE DE CHASSE ---
while True:
    v = api.get_vaisseau(token, VAISSEAU_ID)
    
    if not v or 'positionX' not in v:
        print("⚠️ Vaisseau détruit ou au hangar. Attente (15s)...")
        time.sleep(15)
        continue
        
    curr_x, curr_y = v['positionX'], v['positionY']
    print(f"\n📍 Position actuelle : ({curr_x}, {curr_y}) | HP: {v.get('pointDeVie')}")

    # 1. SCAN LONGUE PORTÉE (Zone de 11x11 autour du vaisseau)
    print("📡 Déploiement du radar longue portée...")
    min_x, max_x = max(0, curr_x - 5), curr_x + 5
    min_y, max_y = max(0, curr_y - 5), curr_y + 5
    
    try:
        zone_data = api.get_map(token, f"{min_x},{max_x}", f"{min_y},{max_y}")
        cible = trouver_ennemi_le_plus_proche(curr_x, curr_y, zone_data)
    except Exception as e:
        print(f"⚠️ Erreur radar : {e}")
        cible = None

    # 2. DÉCISION TACTIQUE
    if cible:
        print(f"🚨 CIBLE ENNEMIE VERROUILLÉE en ({cible['x']}, {cible['y']}) ! [Distance: {cible['dist']} | HP: {cible['hp']}]")
        
        # Si on est à côté -> ON TIRE !
        if cible['dist'] == 1:
            print("⚔️ Ennemi à portée ! FEU À VOLONTÉ (ATTAQUER)...")
            success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "ATTAQUER", cible['x'], cible['y'])
            if success:
                print("💥 Coup au but ! (Recharge 15s)")
            else:
                print(f"⏳ Attente armes / Erreur : {resp}")
            time.sleep(15)
            
        # Sinon -> ON LE POURSUIT !
        else:
            print("🚀 Poursuite engagée...")
            meilleurs_voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible['x'], cible['y'])
            for next_x, next_y in meilleurs_voisins:
                success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
                if success or "indisponible" in str(resp).lower():
                    print(f"✅ Avance vers la cible en ({next_x}, {next_y}).")
                    time.sleep(15)
                    break
    
    # 3. SI AUCUN ENNEMI -> MODE PATROUILLE (Recherche)
    else:
        print("🧭 Aucun ennemi en vue. Mode Patrouille (Recherche de cibles)...")
        # On choisit une direction aléatoire pour balayer la carte
        mouvements_possibles = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(mouvements_possibles)
        
        for dx, dy in mouvements_possibles:
            next_x, next_y = curr_x + dx, curr_y + dy
            success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
            if success or "indisponible" in str(resp).lower():
                print(f"✅ Patrouille vers ({next_x}, {next_y}).")
                time.sleep(15)
                break