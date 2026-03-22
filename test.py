import api
import navigation
import time

# --- CONFIGURATION ---
MON_VAISSEAU_ID = "32b66cd0-c32c-421e-9937-a03123312d98"
CIBLE_ENNEMI_ID = "cd3d2203-27b0-424f-ae54-daa5aa9806a5"

# Dernières coordonnées connues (0, 32)
cible_x = 6
cible_y = 26

token = api.get_token()
print(f"🎯 BOUNTY HUNTER ACTIVÉ : Traque de la cible {CIBLE_ENNEMI_ID[:8]}... 🎯")

while True:
    v = api.get_vaisseau(token, MON_VAISSEAU_ID)
    
    # 1. Vérification de notre vaisseau
    if not v or 'positionX' not in v:
        print("⚠️ Signal perdu ! Ton vaisseau est détruit ou au hangar. (Pause 15s)")
        time.sleep(15)
        continue
        
    curr_x, curr_y = v['positionX'], v['positionY']
    print(f"\n📍 Ma position: ({curr_x}, {curr_y}) | HP: {v.get('pointDeVie')}")

    # 2. RADAR TÊTE CHERCHEUSE : On cherche où est l'ennemi EXACTEMENT
    print("📡 Recherche du signal de la cible...")
    cible_trouvee = False
    try:
        # On scanne une large zone autour de nous
        min_x, max_x = max(0, curr_x - 15), min(39, curr_x + 15)
        min_y, max_y = max(0, curr_y - 15), min(39, curr_y + 15)
        zone_data = api.get_map(token, f"{min_x},{max_x}", f"{min_y},{max_y}")
        
        if zone_data:
            for case in zone_data:
                v_autre = case.get('vaisseau')
                # Si un vaisseau est sur la case, on compare son ID avec notre cible !
                if v_autre and v_autre.get('idVaisseau') == CIBLE_ENNEMI_ID:
                    if v_autre.get('pointDeVie', 0) > 0:
                        cible_x = case.get('coord_x')
                        cible_y = case.get('coord_y')
                        cible_trouvee = True
                        print(f"🚨 CIBLE LOCALISÉE en ({cible_x}, {cible_y}) ! HP Ennemi: {v_autre.get('pointDeVie')}")
                    else:
                        print("💀 LA CIBLE EST DÉJÀ DÉTRUITE ! MISSION ACCOMPLIE !")
                        exit() # On arrête le script, on a gagné !
                    break
    except Exception as e:
        print(f"⚠️ Brouillage radar : {e}")

    if not cible_trouvee:
        print(f"👻 Signal perdu... Maintien du cap vers sa dernière position connue ({cible_x}, {cible_y})")

    # 3. CALCUL DE LA DISTANCE (Vers sa position mise à jour)
    dist = abs(cible_x - curr_x) + abs(cible_y - curr_y)

    # 4. ACTION !
    if dist == 1:
        print(f"⚔️ CIBLE À PORTÉE ! FEU À VOLONTÉ sur ({cible_x}, {cible_y})...")
        success, resp = api.envoyer_ordre(token, MON_VAISSEAU_ID, "ATTAQUER", cible_x, cible_y)
        
        if success:
            print("💥 Coup direct confirmé ! (Recharge 15s)")
        else:
            resp_str = str(resp).lower()
            if "indisponible" in resp_str or "30" in resp_str:
                print("⏳ Armes en surchauffe, attente de refroidissement...")
            else:
                print(f"⚠️ Erreur de tir : {resp}")
        time.sleep(15)

    elif dist > 1:
        print(f"🚀 Distance : {dist} cases. Poursuite en cours vers ({cible_x}, {cible_y})...")
        meilleurs_voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible_x, cible_y)
        a_bouge = False
        
        for next_x, next_y in meilleurs_voisins:
            print(f"Tentative d'avancer sur la case ({next_x}, {next_y})...")
            success, resp = api.envoyer_ordre(token, MON_VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
            
            if success:
                print(f"✅ Déplacement validé par le serveur !")
                a_bouge = True
                time.sleep(5)
                break
            else:
                # 🛑 LE DIAGNOSTIC EST ICI : On affiche la vraie réponse du serveur
                print(f"❌ Le serveur a refusé le déplacement. Raison : {resp}")
                
                resp_str = str(resp).lower()
                if "30" in resp_str or "indisponible" in resp_str:
                    print("⏳ C'est bien un cooldown. Le vaisseau est lourd, on attend 45s...")
                    time.sleep(45)
                    a_bouge = True
                    break
                
        if not a_bouge:
            print("🧱 Impossible d'avancer dans aucune direction ! Pause 15s...")
            time.sleep(15)
            
    else:
        print("⚠️ Vous êtes SUR la même case que l'ennemi. Recul tactique pour armer les canons !")
        api.envoyer_ordre(token, MON_VAISSEAU_ID, "DEPLACEMENT", curr_x + 1, curr_y)
        time.sleep(15)