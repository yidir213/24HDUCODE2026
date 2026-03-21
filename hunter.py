import api
import navigation
import time

# --- CONFIGURATION ---
VAISSEAU_ID = "ccad5233-32ee-4506-b113-8fa455652781" # Ton Chasseur
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c" # TON VRAI ID D'ÉQUIPE (Sudo Win)

token = api.get_token()
print("👁️ ACTIVATION DE L'ŒIL DE DIEU (WALLHACK + SÉCURITÉ MAXIMALE + DEBUG) 👁️")

def trouver_ennemi_le_plus_proche(curr_x, curr_y, map_data):
    ennemis = []
    for case in map_data:
        v_autre = case.get('vaisseau')
        
        if v_autre:
            ex, ey = case.get('coord_x', -1), case.get('coord_y', -1)
            hp = v_autre.get('pointDeVie', 0)
            
            # 1. On cherche à qui appartient ce vaisseau de manière ultra-robuste
            proprio_v = v_autre.get('proprietaire')
            proprio_c = case.get('proprietaire')
            
            proprio_id = None
            if proprio_v:
                proprio_id = proprio_v.get('idEquipe') if isinstance(proprio_v, dict) else proprio_v
            elif proprio_c:
                proprio_id = proprio_c.get('idEquipe') if isinstance(proprio_c, dict) else proprio_c
                
            dist = abs(ex - curr_x) + abs(ey - curr_y)
            
            # --- 👁️ AFFICHAGE RADAR DIRECT POUR TOI ---
            if dist <= 2 and dist > 0:
                print(f"👀 CONTACT VISUEL en ({ex}, {ey}) | HP: {hp} | ID_Equipe: {proprio_id}")
            # ------------------------------------------

            # 2. VERROUS DE SÉCURITÉ
            if dist == 0:
                continue # C'est nous-même
            if proprio_id == TEAM_ID:
                if dist <= 2:
                    print(f"🤝 Allié ignoré en ({ex}, {ey})")
                continue # C'est un de nos vaisseaux
                
            # 3. VERROUILLAGE CIBLE
            if hp > 0:
                ennemis.append({'x': ex, 'y': ey, 'dist': dist, 'hp': hp, 'nom': v_autre.get('nom', 'Ennemi')})
    
    if ennemis:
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
    
    print(f"\n📍 Position : ({curr_x}, {curr_y}) | HP: {v.get('pointDeVie')}")

    print("📡 Balayage satellite en cours...")
    min_x = max(0, curr_x - 30)
    max_x = min(39, curr_x + 30) # 🚧 On bloque la vision à la bordure de la carte
    min_y = max(0, curr_y - 30)
    max_y = min(39, curr_y + 30) # 🚧 On bloque la vision à la bordure de la carte
    try:
        zone_data = api.get_map(token, f"{min_x},{max_x}", f"{min_y},{max_y}")
        cible = trouver_ennemi_le_plus_proche(curr_x, curr_y, zone_data) 
    except Exception as e:
        print(f"⚠️ Erreur radar : {e}")
        cible = None
        time.sleep(5)
        continue

    # 2. DÉCISION TACTIQUE
    if cible:
        print(f"🚨 CIBLE DÉTECTÉE : '{cible['nom']}' en ({cible['x']}, {cible['y']}) ! [Dist: {cible['dist']} | HP: {cible['hp']}]")
        
        # S'il est à côté -> ON TIRE !
        if cible['dist'] == 1:
            print("⚔️ MISE À MORT (ATTAQUER)...")
            success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "ATTAQUER", cible['x'], cible['y'])
            if success:
                print("💥 Frappe confirmée ! (Recharge...)")
            else:
                resp_str = str(resp).lower()
                if "indisponible" in resp_str or "30" in resp_str:
                    print("⏳ Armes en refroidissement...")
                else:
                    print(f"⚠️ Échec du tir : {resp}")
            time.sleep(15)
            
        # Sinon -> ON FONCE DESSUS !
        else:
            print("🚀 Trajectoire d'interception calculée. En route...")
            meilleurs_voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible['x'], cible['y'])
            a_bouge = False
            
            for next_x, next_y in meilleurs_voisins:
                success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
                resp_str = str(resp).lower()
                
                if success:
                    print(f"✅ Déplacement vers ({next_x}, {next_y}).")
                    a_bouge = True
                    time.sleep(15)
                    break
                elif "indisponible" in resp_str or "30" in resp_str:
                    print("⏳ Moteurs en refroidissement...")
                    a_bouge = True
                    time.sleep(15)
                    break
            
            if not a_bouge:
                print("🚨 Impossible d'avancer (Bloqué). Pause 15s...")
                time.sleep(15)
    else:
        print("🌍 Aucun ennemi sur le continent ! Attente de nouvelles cibles (15s)...")
        time.sleep(15)