import api
import navigation
import time

VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" # Ton Chasseur 0
CIBLE_X = 15
CIBLE_Y = 0

print("Initialisation du bot de conquête...")
token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()

# BOUCLE AUTOMATIQUE DU BOT
while True:
    vaisseau = api.get_vaisseau(token, VAISSEAU_ID)
    v_x, v_y = vaisseau['positionX'], vaisseau['positionY']
    print(f"\n📍 Position actuelle : X={v_x}, Y={v_y}")

    # 1. Sommes-nous arrivés ?
    if navigation.est_adjacent(v_x, v_y, CIBLE_X, CIBLE_Y):
        print("🎯 En orbite ! Lancement de la conquête...")
        succes, reponse = api.envoyer_ordre(token, VAISSEAU_ID, "CONQUERIR", CIBLE_X, CIBLE_Y)
        
        if succes:
            print("🏆 VICTOIRE ! Planète conquise avec succès !")
            print("Détails :", reponse)
            break # Fin du script, on a gagné !
        else:
            reponse_str = str(reponse).lower()
            if "indisponible" in reponse_str or "disponibilit" in reponse_str:
                print(f"⏳ Armes en cours de rechargement... On patiente 10 secondes.\nMessage serveur: {reponse}")
                time.sleep(10)
                continue # On reboucle pour retenter la conquête !
            else:
                print("❌ Erreur lors de la conquête :", reponse)
                break # Erreur grave, on arrête

    # 2. On récupère les meilleures routes possibles (si on n'est pas encore arrivé)
    meilleurs_voisins = navigation.obtenir_voisins_possibles(v_x, v_y, CIBLE_X, CIBLE_Y)
    deplacement_reussi = False
    
    # 3. On essaie les cases l'une après l'autre
    for next_x, next_y in meilleurs_voisins:
        print(f"Tentative vers X={next_x}, Y={next_y}...")
        succes, reponse = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
        
        if succes:
            print("✅ Déplacement réussi !")
            deplacement_reussi = True
            time.sleep(2)
            break
        else:
            reponse_str = str(reponse).lower()
            if "indisponible" in reponse_str or "disponibilit" in reponse_str or "30" in reponse_str:
                print("⏳ Moteurs en recharge. On patiente 70 secondes...")
                time.sleep(70)
                deplacement_reussi = True 
                break 
            elif "obstacle" in reponse_str or "inaccessible" in reponse_str:
                print("🧱 Obstacle cosmique détecté ! On essaie la case suivante...")
                continue 
            else:
                print("❌ Erreur inattendue :", reponse)
                time.sleep(10)
                break

    if not deplacement_reussi:
        print("🚨 Bloqué ! Toutes les cases autour sont des obstacles.")
        break