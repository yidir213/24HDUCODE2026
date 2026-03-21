import api
import time

# --- CONFIGURATION ---
# Mets l'ID de ton Vaisseau 1 (le Chasseur léger 1)
VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" 

import navigation # 🚀 TON SYSTÈME DE NAVIGATION INTELLIGENT


CIBLES = [
    
    {"nom": "Cristophsis F", "x": 20, "y": 6}
]

token = api.get_token()
print("⚔️ DÉMARRAGE DU BOMBARDEMENT INTELLIGENT ⚔️")

for cible in CIBLES:
    print(f"\n🚀 NOUVELLE CIBLE : {cible['nom']} en ({cible['x']}, {cible['y']})")
    
    while True:
        v = api.get_vaisseau(token, VAISSEAU_ID)
        if not v:
            time.sleep(5); continue
            
        curr_x, curr_y = v['positionX'], v['positionY']
        
        # 1. SI ON EST À PORTÉE (Adjacents) -> ON ATTAQUE !
        if navigation.est_adjacent(curr_x, curr_y, cible['x'], cible['y']):
            print(f"🎯 À portée de {cible['nom']} ! Feu (ATTAQUER)...")
            success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "CONQUERIR", cible['x'], cible['y'])
            
            if success:
                print("💥 Frappe réussie ! Les défenses faiblissent. (Recharge : 15s)")
                time.sleep(15)
                continue 
            else:
                resp_str = str(resp).lower()
                if "indisponible" in resp_str or "30" in resp_str:
                    print("⏳ Armes en refroidissement...")
                    time.sleep(15)
                    continue
                else:
                    # Si l'attaque échoue (les PV sont à 0), on passe à l'abordage !
                    print(f"⚠️ Défenses détruites ! Tentative de CAPTURE (CONQUERIR)...")
                    s_conq, r_conq = api.envoyer_ordre(token, VAISSEAU_ID, "CONQUERIR", cible['x'], cible['y'])
                    
                    if s_conq:
                        print(f"🏆 VICTOIRE ! {cible['nom']} est à nous (+500 pts) !")
                        time.sleep(15)
                        break # On passe à la planète suivante dans la liste !
                    else:
                        print(f"❌ Échec de la capture : {r_conq}")
                        time.sleep(15)
                        break 

        # 2. SINON, NAVIGATION INTELLIGENTE VERS LA CIBLE
        else:
            # On utilise ton super algorithme pour trouver le meilleur chemin !
            meilleurs_voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible['x'], cible['y'])
            
            for next_x, next_y in meilleurs_voisins:
                print(f"🛰️ Mouvement vers ({next_x}, {next_y})...")
                success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
                
                resp_str = str(resp).lower()
                
                # Si ça marche, ou si on est juste en cooldown sur le bon chemin
                if success or "indisponible" in resp_str:
                    if success:
                        print("✅ Déplacement réussi.")
                    else:
                        print("⏳ Cooldown actif.")
                    time.sleep(15)
                    break # On sort de la boucle des voisins, on attend le prochain tour
                else:
                    print(f"🧱 Obstacle en ({next_x}, {next_y}), on essaie une autre route...")
                    # Pas de sleep ici, on essaie immédiatement la case suivante !