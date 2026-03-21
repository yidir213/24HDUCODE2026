import api
import navigation
import time

# --- CONFIGURATION ---
VAISSEAU_ID = "688c9edb-6ade-481c-b07a-d6af0c8f4379" # On va utiliser ton Chasseur 1 pour miner !

# La Mine
MINE_X = 13
MINE_Y = 4

# Ta Base pour déposer
BASE_X = 17
BASE_Y = 2

# État du vaisseau
ETAT_ALLER_MINER = 0
ETAT_RETOURNER_BASE = 1
etat_actuel = ETAT_ALLER_MINER


def empty(x,y):

    v_x, v_y = 19,2
    dist = 0

    var = api.get_map(token, f"{v_x-dist},{v_x+dist}",f"{v_y-dist},{v_y+dist}")
    return var[0]['planete']['mineraiDisponible'] == 0 

def closest():
    v_x, v_y = 17,2
    dist = 4

    var = api.get_map(token, f"{v_x-dist},{v_x+dist}",f"{v_y-dist},{v_y+dist}")
    mini = (0,0)
    for i in var:
        if i['planete']['mineraiDisponible'] != 0:
            if max(abs(17 - i['planete']['coord_x']), abs(2 - i['planete']['coord_y'])) < max(abs(17 - mini[0]), abs(2 - mini[1])):
                mini = i['planete']['coord_x'],i['planete']['coord_y']
    print(mini)
    return mini
        

print("🚀 Démarrage du Bot Mineur...")
token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()

def gerer_action(succes, reponse):
    """Gère le cooldown ou les erreurs de déplacement/action"""
    if succes:
        print("✅ Succès !")
        time.sleep(24)
        return True
    
    reponse_str = str(reponse).lower()
    print(reponse_str)
    if "indisponible" in reponse_str or "disponibilit" in reponse_str or "30" in reponse_str:
        print("⏳ Cooldown... attente de 20s.")
        time.sleep(24)
        return False # Faux, on n'a pas réussi l'action, il faut réessayer
    elif "obstacle" in reponse_str or "inaccessible" in reponse_str:
        print("🧱 Obstacle détecté.")
        return False # Faux, c'est un obstacle
    else:
        print("❌ Erreur :", reponse)
        time.sleep(5)
        return False

# --- BOUCLE PRINCIPALE ---
while True:
    vaisseau = api.get_vaisseau(token, VAISSEAU_ID)
    # --- SECURITÉ RÉSEAU ---
    if vaisseau is None:
        print("🔌 Le serveur ne répond pas. Nouvelle tentative dans 5 secondes...")
        time.sleep(10)
        continue # On recommence le tour de boucle
    v_x, v_y = vaisseau['positionX'], vaisseau['positionY']
    minerai_transport = vaisseau.get('mineraiTransporte', 0)
    capacite_max = vaisseau['type'].get('capaciteTransport', 20)

    print(f"\n📍 Position : ({v_x}, {v_y}) | 📦 Cargaison : {minerai_transport}/{capacite_max}")

    # --- LOGIQUE D'ÉTAT ---
    if minerai_transport >= capacite_max:
        print("⚠️ Soute pleine ! Retour à la base.")
        etat_actuel = ETAT_RETOURNER_BASE
    elif minerai_transport == 0 and etat_actuel == ETAT_RETOURNER_BASE:
        print("🔄 Soute vide ! Reprise du minage.")
        etat_actuel = ETAT_ALLER_MINER
    
    if empty(MINE_X,MINE_Y):
        MINE_X,MINE_Y = closest() 

    # --- ACTIONS ---
    cible_x = MINE_X if etat_actuel == ETAT_ALLER_MINER else BASE_X
    cible_y = MINE_Y if etat_actuel == ETAT_ALLER_MINER else BASE_Y

    # Sommes-nous arrivés à destination (adjacents à la cible) ?
    if navigation.est_adjacent(v_x, v_y, cible_x, cible_y):
        if etat_actuel == ETAT_ALLER_MINER:
            print("⛏️ En orbite de la mine. Récolte en cours...")
            succes, reponse = api.envoyer_ordre(token, VAISSEAU_ID, "RECOLTER", cible_x, cible_y)
            gerer_action(succes, reponse)
        else:
            print("💰 En orbite de la base. Dépôt des ressources...")
            succes, reponse = api.envoyer_ordre(token, VAISSEAU_ID, "DEPOSER", cible_x, cible_y)
            gerer_action(succes, reponse)
    else:
        # Navigation vers la cible
        print(f"target:{cible_x };{cible_y}")
        meilleurs_voisins = navigation.obtenir_voisins_possibles(v_x, v_y, cible_x, cible_y)
        for next_x, next_y in meilleurs_voisins:
            print(f"Déplacement vers X={next_x}, Y={next_y}...")
            succes, reponse = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)
            
            # Si succès ou cooldown, on arrête d'essayer les autres cases
            if succes or "indisponible" in str(reponse).lower():
                gerer_action(succes, reponse)
                break

