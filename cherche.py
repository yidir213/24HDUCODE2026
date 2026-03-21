import api
import time

# --- CONFIGURATION ---
VAISSEAU_ID_2 = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" 
# On vise des zones différentes pour trouver des planètes vierges
DESTINATIONS = [(10, 5), (5, 10), (20, 20)] 

token = api.get_token()

for cible_x, cible_y in DESTINATIONS:
    print(f"🚀 Mission Exploration vers : ({cible_x}, {cible_y})")
    
    while True:
        v = api.get_vaisseau(token, VAISSEAU_ID_2)
        if not v: time.sleep(5); continue
            
        curr_x, curr_y = v['positionX'], v['positionY']
        if curr_x == cible_x and curr_y == cible_y: break

        # Calcul du mouvement
        next_x = curr_x + (1 if cible_x > curr_x else -1 if cible_x < curr_x else 0)
        next_y = curr_y + (1 if cible_y > curr_y else -1 if cible_y < curr_y else 0)

        print(f"🛰️ Tentative MOVE : ({curr_x}, {curr_y}) -> ({next_x}, {next_y})")
        
        # --- L'ORDRE AVEC LE BON MOT CLÉ 'MOVE' ---
        success, resp = api.envoyer_ordre(token, VAISSEAU_ID_2, "MOVE", next_x, next_y)
        
        if success:
            print("✅ Déplacement réussi. Cooldown...")
            time.sleep(15)
        else:
            print(f"⚠️ Réponse Serveur : {resp}")
            # Si on est bloqué, on tente de CONQUÉRIR la case devant
            if "obstacle" in str(resp).lower() or "occupied" in str(resp).lower():
                print("🚩 OBSTACLE ! Tentative de CONQUER...")
                api.envoyer_ordre(token, VAISSEAU_ID_2, "CONQUER", next_x, next_y)
                time.sleep(15)
            
            # On essaie de contourner par X uniquement
            api.envoyer_ordre(token, VAISSEAU_ID_2, "MOVE", next_x, curr_y)
            time.sleep(15)