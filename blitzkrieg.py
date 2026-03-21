import api
import time

# --- CONFIGURATION ---
VAISSEAU_ID_2 = "44b853cb-94e9-4d62-b54d-2c08d6d0ce19" # Ton vaisseau d'attaque

# Nos vraies cibles (avec des points de vie à descendre)
CIBLES = [
    {"nom": "Palaven Beta", "x": 16, "y": 1},
    {"nom": "Ord Zat", "x": 15, "y": 4},
    {"nom": "Bothawui Rex", "x": 17, "y": 5}
]

token = api.get_token()
print("⚔️ OPÉRATION BLITZKRIEG (MODE LÉGITIME) ⚔️")

for cible in CIBLES:
    print(f"\n🚀 EN ROUTE VERS : {cible['nom']} en ({cible['x']}, {cible['y']})")
    
    while True:
        v = api.get_vaisseau(token, VAISSEAU_ID_2)
        if not v:
            time.sleep(5); continue
            
        curr_x, curr_y = v['positionX'], v['positionY']
        dist = abs(curr_x - cible['x']) + abs(curr_y - cible['y'])
        
        # 1. SI ON EST À PORTÉE DE TIR (Distance 1)
        if dist == 1:
            print(f"🎯 Cible verrouillée sur {cible['nom']} ! Feu à volonté (ATTAQUER) !")
            success, resp = api.envoyer_ordre(token, VAISSEAU_ID_2, "ATTAQUER", cible['x'], cible['y'])
            
            if success:
                print("💥 Frappe réussie ! On réduit ses Points de Vie. (Attente 15s...)")
                time.sleep(15)
                continue # On boucle pour tirer encore !
            else:
                resp_str = str(resp).lower()
                if "indisponible" in resp_str or "30" in resp_str:
                    print(f"⏳ Armes en recharge... {resp.get('message', '')}")
                    time.sleep(15)
                    continue
                else:
                    # Si on ne peut plus attaquer (probablement parce que la planète a 0 HP !)
                    print(f"⚠️ La cible ne peut plus être attaquée. Tentative de CAPTURE (CONQUERIR) !")
                    s_conq, r_conq = api.envoyer_ordre(token, VAISSEAU_ID_2, "CONQUERIR", cible['x'], cible['y'])
                    
                    if s_conq:
                        print(f"🏆 VICTOIRE !!! La planète {cible['nom']} est à nous (+500 pts) !")
                        time.sleep(15)
                        break # On passe à la planète suivante
                    else:
                        print(f"❌ Échec de la capture : {r_conq}")
                        print("➡️ Impossible de prendre cette planète, on passe à la suivante.")
                        break # On passe à la cible suivante
                        
        # 2. SINON, ON SE DÉPLACE VERS LA CIBLE
        else:
            dx = 1 if cible['x'] > curr_x else -1 if cible['x'] < curr_x else 0
            dy = 1 if cible['y'] > curr_y else -1 if cible['y'] < curr_y else 0
            next_x, next_y = curr_x + dx, curr_y + dy
            
            print(f"🛰️ Navigation vers ({next_x}, {next_y})...")
            success, resp = api.envoyer_ordre(token, VAISSEAU_ID_2, "DEPLACEMENT", next_x, next_y)
            
            if success:
                time.sleep(15)
            else:
                if "indisponible" in str(resp).lower():
                    time.sleep(15)
                else:
                    # Obstacle, on contourne
                    print("🧱 Obstacle détecté. Contournement...")
                    if dx != 0 and api.envoyer_ordre(token, VAISSEAU_ID_2, "DEPLACEMENT", curr_x + dx, curr_y)[0]:
                        time.sleep(15)
                    elif dy != 0 and api.envoyer_ordre(token, VAISSEAU_ID_2, "DEPLACEMENT", curr_x, curr_y + dy)[0]:
                        time.sleep(15)
                    else:
                        time.sleep(15)