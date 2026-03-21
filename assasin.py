import api
import navigation
import time

# --- CONFIGURATION ---
VAISSEAU_ID = "c9d2d34f1-c5de-4d9d-ac91-376535e7cdf5" # Ton vaisseau
CIBLE_X = 3
CIBLE_Y = 8

token = api.get_token()
print(f"🎯 MISSION ASSASSINAT : Cible verrouillée en ({CIBLE_X}, {CIBLE_Y}) 🎯")

while True:
    v = api.get_vaisseau(token, VAISSEAU_ID)
    
    # Sécurité anti-crash
    if not v or 'positionX' not in v:
        print("⚠️ Signal perdu ! Vaisseau détruit ou au hangar. (Pause 15s)")
        time.sleep(15)
        continue
        
    curr_x, curr_y = v['positionX'], v['positionY']
    print(f"\n📍 Position actuelle: ({curr_x}, {curr_y}) | HP: {v.get('pointDeVie')}")

    # Calcul de la distance
    dist = abs(CIBLE_X - curr_x) + abs(CIBLE_Y - curr_y)

    # 1. SI ON EST À PORTÉE DE TIR (Distance = 1)
    if dist == 1:
        print(f"⚔️ Ennemi à portée ! FEU À VOLONTÉ sur ({CIBLE_X}, {CIBLE_Y})...")
        success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "ATTAQUER", CIBLE_X, CIBLE_Y)
        
        if success:
            print("💥 Coup direct confirmé ! (Recharge 15s)")
        else:
            resp_str = str(resp).lower()
            if "indisponible" in resp_str or "30" in resp_str:
                print("⏳ Armes en surchauffe, attente de refroidissement...")
            else:
                print(f"⚠️ Erreur de tir : {resp}")
        time.sleep(15)

    # 2. SI ON EST TROP LOIN -> ON FONCE SUR LUI
    elif dist > 1:
        print(f"🚀 Distance : {dist} cases. Interception en cours...")
        meilleurs_voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, CIBLE_X, CIBLE_Y)
        a_bouge = False
        
        for next_x, next_y in meilleurs_voisins:
            success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
            resp_str = str(resp).lower()
            
            if success:
                print(f"✅ Avancée vers ({next_x}, {next_y}).")
                a_bouge = True
                time.sleep(15)
                break
            elif "indisponible" in resp_str or "30" in resp_str:
                print("⏳ Moteurs en refroidissement, on attend...")
                a_bouge = True
                time.sleep(15)
                break
                
        if not a_bouge:
            print("🧱 Obstacle sur la route. Contournement difficile (Pause 15s)...")
            time.sleep(15)
            
    # 3. SI ON EST SUR LA MÊME CASE (Ne devrait pas arriver, mais au cas où)
    else:
        print("⚠️ Vous êtes SUR la même case que l'ennemi. Recul tactique nécessaire pour tirer !")
        time.sleep(15)