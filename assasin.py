import api
import navigation
import time

# --- CONFIGURATION EXACTE ---
MON_VAISSEAU_ID = "2b32edc0-5523-40bc-b727-aff498ca3a36" 
CIBLE_ENNEMI_ID = "a3361ffc-78ac-4192-bcdf-deff6340293e"

# Dernières coordonnées connues
cible_x = 28
cible_y = 55

token = api.get_token()
print(f"🎯 BOUNTY HUNTER ACTIVÉ : Traque de la cible {CIBLE_ENNEMI_ID[:8]}... 🎯")

# 🧠 MÉMOIRE DU PILOTE
cases_interdites = set()

while True:
    v = api.get_vaisseau(token, MON_VAISSEAU_ID)
    
    if not v or 'positionX' not in v:
        print("⚠️ Signal perdu ! Ton vaisseau est détruit ou au hangar. (Pause 15s)")
        time.sleep(15)
        continue
        
    curr_x, curr_y = v['positionX'], v['positionY']
    print(f"\n📍 Ma position: ({curr_x}, {curr_y}) | HP: {v.get('pointDeVie')}")

    # RADAR TÊTE CHERCHEUSE
    print("📡 Recherche du signal de la cible...")
    cible_trouvee = False
    try:
        min_x, max_x = max(0, curr_x - 15), min(39, curr_x + 15)
        min_y, max_y = max(0, curr_y - 15), min(39, curr_y + 15)
        zone_data = api.get_map(token, f"{min_x},{max_x}", f"{min_y},{max_y}")
        
        if zone_data:
            for case in zone_data:
                v_autre = case.get('vaisseau')
                if v_autre and v_autre.get('idVaisseau') == CIBLE_ENNEMI_ID:
                    if v_autre.get('pointDeVie', 0) > 0:
                        cible_x = case.get('coord_x')
                        cible_y = case.get('coord_y')
                        cible_trouvee = True
                        print(f"🚨 CIBLE LOCALISÉE en ({cible_x}, {cible_y}) ! HP Ennemi: {v_autre.get('pointDeVie')}")
                    else:
                        print("💀 LA CIBLE EST DÉJÀ DÉTRUITE ! MISSION ACCOMPLIE !")
                        exit() 
                    break
    except Exception as e:
        print(f"⚠️ Brouillage radar : {e}")

    if not cible_trouvee:
        print(f"👻 Signal perdu... Maintien du cap vers sa dernière position connue ({cible_x}, {cible_y})")

    # 📏 NOUVEAU CALCUL DE DISTANCE (Prend en compte les diagonales !)
    dist = max(abs(cible_x - curr_x), abs(cible_y - curr_y))

    # ACTION !
    if dist == 1:
        print(f"⚔️ CIBLE À PORTÉE ! FEU À VOLONTÉ sur ({cible_x}, {cible_y})...")
        success, resp = api.envoyer_ordre(token, MON_VAISSEAU_ID, "ATTAQUER", cible_x, cible_y)
        
        if success:
            print("💥 Coup direct confirmé ! (Recharge 15s)")
            time.sleep(15)
        else:
            resp_str = str(resp).lower()
            if "indisponible" in resp_str or "30" in resp_str:
                print("⏳ Armes en surchauffe, attente de refroidissement...")
                time.sleep(15)
            else:
                print(f"⚠️ Erreur de tir : {resp}")
                time.sleep(15)

    elif dist > 1:
        print(f"🚀 Distance : {dist} cases. Poursuite en cours vers ({cible_x}, {cible_y})...")
        meilleurs_voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible_x, cible_y)
        a_bouge = False
        
        for next_x, next_y in meilleurs_voisins:
            # 🛡️ VÉRIFICATION DE LA MÉMOIRE
            if (next_x, next_y) in cases_interdites:
                print(f"⏩ On ignore ({next_x}, {next_y}) : Obstacle connu.")
                continue

            print(f"Tentative d'avancer sur la case ({next_x}, {next_y})...")
            success, resp = api.envoyer_ordre(token, MON_VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
            
            if success:
                print(f"✅ Déplacement validé par le serveur !")
                a_bouge = True
                time.sleep(15) # Attente pour vaisseau lourd
                break
            else:
                resp_str = str(resp).lower()
                
                # 🛑 ENREGISTREMENT DE L'OBSTACLE DANS LA MÉMOIRE
                if "capitale" in resp_str or "inaccessible" in resp_str or "obstacle" in resp_str:
                    print(f"🚫 MUR DÉTECTÉ ! Mémorisation de l'obstacle en ({next_x}, {next_y}).")
                    cases_interdites.add((next_x, next_y))
                    continue # On essaie immédiatement la prochaine case de la liste
                
                elif "30" in resp_str or "indisponible" in resp_str:
                    print("⏳ Cooldown serveur. On attend 45s...")
                    time.sleep(45)
                    a_bouge = True
                    break
                else:
                    print(f"❌ Refusé : {resp}")
                    
        if not a_bouge:
            print("🧱 Impossible d'avancer dans aucune direction ! Pause 15s...")
            time.sleep(15)
            
    else:
        print("⚠️ Vous êtes SUR la même case que l'ennemi. Recul tactique pour armer les canons !")
        # Recul intelligent (pas de crash hors-carte)
        recul_x = curr_x + 1 if curr_x < 39 else curr_x - 1
        api.envoyer_ordre(token, MON_VAISSEAU_ID, "DEPLACEMENT", recul_x, curr_y)
        time.sleep(45)