import api
import navigation
import time

# --- CONFIGURATION ---
VAISSEAU_ID = "bff4ce7e-4db9-4331-9fdd-11107c614404"

MINE_X = 0
MINE_Y = 0

BASE_X = 6
BASE_Y = 2

ETAT_ALLER_MINER = 0
ETAT_RETOURNER_BASE = 1
etat_actuel = ETAT_ALLER_MINER

# --- CACHE POUR LES OBSTACLES ---
cases_occupees = set()
cases_bloquees = set()
derniere_maj_obstacles = 0


def empty(x, y):
    """Vérifie si une mine est vide"""
    try:
        var = api.get_map(token, f"{x},{x}", f"{y},{y}")
        return var[0]['planete']['mineraiDisponible'] == 0
    except:
        return False


def closest():
    """Trouve la mine avec minerai la plus proche"""
    v_x, v_y = BASE_X, BASE_Y
    dist = 6
    
    try:
        var = api.get_map(token, f"{v_x-dist},{v_x+dist}", f"{v_y-dist},{v_y+dist}")
    except:
        print("⚠️ Erreur lors de la requête map")
        return MINE_X, MINE_Y
    
    mini = None
    min_distance = float('inf')
    
    for i in var:
        if i['planete']['mineraiDisponible'] > 0:
            coord_x = i['planete']['coord_x']
            coord_y = i['planete']['coord_y']
            distance = abs(v_x - coord_x) + abs(v_y - coord_y)
            
            if distance < min_distance:
                min_distance = distance
                mini = (coord_x, coord_y)
    
    if mini:
        print(f"🎯 Mine trouvée à {mini}")
        return mini
    else:
        return MINE_X, MINE_Y


def obtenir_cases_adjacentes(x, y):
    """Retourne toutes les 8 cases adjacentes (+ diagonales)"""
    cases = []
    for dx in [-1, 0, 1]:
        for dy in [-1, 0, 1]:
            if dx == 0 and dy == 0:
                continue
            cases.append((x + dx, y + dy))
    return cases


def obtenir_chemin_alternatif(v_x, v_y, cible_x, cible_y):
    """Trouve un chemin en contournant les obstacles connus"""
    global cases_occupees, cases_bloquees
    
    # Les 8 directions possibles
    directions = [
        (0, 1), (1, 0), (-1, 0), (0, -1),  # Cardinal
        (1, 1), (-1, -1), (1, -1), (-1, 1)  # Diagonal
    ]
    
    # Trier les directions par proximité avec la cible
    directions.sort(
        key=lambda d: abs((v_x + d[0]) - cible_x) + abs((v_y + d[1]) - cible_y)
    )
    
    meilleurs_mouvements = []
    
    for dx, dy in directions:
        next_x, next_y = v_x + dx, v_y + dy
        
        # Vérifier que la case n'est pas bloquée
        if (next_x, next_y) not in cases_occupees and (next_x, next_y) not in cases_bloquees:
            meilleurs_mouvements.append((next_x, next_y))
    
    return meilleurs_mouvements


def gerer_action(succes, reponse):
    """Gère le cooldown ou les erreurs"""
    global cases_occupees, cases_bloquees
    
    if succes:
        print("✅ Succès !")
        time.sleep(24)
        return True
    
    reponse_str = str(reponse).lower()
    print(f"⚠️ Réponse: {reponse_str}")
    
    if "indisponible" in reponse_str or "disponibilit" in reponse_str or "30" in reponse_str:
        print("⏳ Cooldown détecté... attente de 24s.")
        time.sleep(24)
        return False
    
    elif "409" in reponse_str or "occupée" in reponse_str or "conflict" in reponse_str:
        print("🚨 Case occupée par un vaisseau ! Contournement en cours...")
        # Marquer cette case comme temporairement bloquée
        # (on l'extrait de la réponse ou on la marque générique)
        cases_occupees.add((0, 0))  # À adapter selon ta réponse API
        return False  # On va réessayer avec une autre case
    
    elif "obstacle" in reponse_str or "inaccessible" in reponse_str:
        print("🧱 Obstacle détecté, contournement...")
        return False
    
    else:
        print(f"❌ Erreur inconnue: {reponse}")
        time.sleep(5)
        return False


def essayer_deplacement(vaisseau_id, v_x, v_y, cible_x, cible_y, max_tentatives=4):
    """Essaye de se déplacer en contournant les obstacles"""
    global cases_occupees, cases_bloquees
    
    tentatives = 0
    meilleurs_mouvements = obtenir_chemin_alternatif(v_x, v_y, cible_x, cible_y)
    
    for next_x, next_y in meilleurs_mouvements:
        if tentatives >= max_tentatives:
            print(f"⚠️ Impossible de se déplacer après {max_tentatives} tentatives")
            return False
        
        tentatives += 1
        print(f"🔄 Tentative {tentatives}/{max_tentatives} : Déplacement vers ({next_x}, {next_y})...")
        
        succes, reponse = api.envoyer_ordre(token, vaisseau_id, "DEPLACEMENT", next_x, next_y)
        
        if succes:
            print(f"✅ Déplacement réussi vers ({next_x}, {next_y})")
            time.sleep(24)
            return True
        
        reponse_str = str(reponse).lower()
        
        # Gérer les cooldowns
        if "indisponible" in reponse_str or "disponibilit" in reponse_str:
            print("⏳ Cooldown global, attente 24s...")
            time.sleep(24)
            return False  # On sort et on réessayera au prochain cycle
        
        # Marquer cette case comme bloquée pour ce cycle
        if "409" in reponse_str or "occupée" in reponse_str:
            print(f"   ❌ Case ({next_x}, {next_y}) occupée, on essaie la suivante...")
            cases_bloquees.add((next_x, next_y))
            continue
        
        # Même logique pour les obstacles
        if "obstacle" in reponse_str or "inaccessible" in reponse_str:
            print(f"   ❌ Case ({next_x}, {next_y}) inaccessible, on essaie la suivante...")
            cases_bloquees.add((next_x, next_y))
            continue
        
        # Autre erreur
        print(f"   ❌ Erreur: {reponse}")
        time.sleep(3)
        continue
    
    # Aucun mouvement n'a réussi
    print("🛑 Tous les mouvements ont échoué, attente avant nouvelle tentative...")
    return False


print("🚀 Démarrage du Bot Mineur RÉSILIENT...")
token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()

cycles_sans_progres = 0

# --- BOUCLE PRINCIPALE ---
while True:
    vaisseau = api.get_vaisseau(token, VAISSEAU_ID)
    
    if vaisseau is None:
        print("🔌 Le serveur ne répond pas. Nouvelle tentative dans 10 secondes...")
        time.sleep(10)
        continue
    
    v_x, v_y = vaisseau['positionX'], vaisseau['positionY']
    minerai_transport = vaisseau.get('mineraiTransporte', 0)
    capacite_max = vaisseau['type'].get('capaciteTransport', 20)

    print(f"\n📍 Position : ({v_x}, {v_y}) | 📦 Cargaison : {minerai_transport}/{capacite_max}")

    # --- LOGIQUE D'ÉTAT ---
    if minerai_transport >= capacite_max:
        print("⚠️ Soute pleine ! Retour à la base.")
        etat_actuel = ETAT_RETOURNER_BASE
        cases_bloquees.clear()  # Reset les cases bloquées temporairement
    elif minerai_transport == 0 and etat_actuel == ETAT_RETOURNER_BASE:
        print("🔄 Soute vide ! Reprise du minage.")
        etat_actuel = ETAT_ALLER_MINER
        cases_bloquees.clear()
    
    # Vérifier si la mine actuelle est vide
    if empty(MINE_X, MINE_Y):
        MINE_X, MINE_Y = closest()

    # --- DÉFINIR LA CIBLE ---
    cible_x = MINE_X if etat_actuel == ETAT_ALLER_MINER else BASE_X
    cible_y = MINE_Y if etat_actuel == ETAT_ALLER_MINER else BASE_Y

    # --- VÉRIFIER SI ON EST ADJACENT ---
    if navigation.est_adjacent(v_x, v_y, cible_x, cible_y):
        if etat_actuel == ETAT_ALLER_MINER:
            print("⛏️ En orbite de la mine. Récolte en cours...")
            succes, reponse = api.envoyer_ordre(token, VAISSEAU_ID, "RECOLTER", cible_x, cible_y)
            if succes:
                print("✅ Minerai récolté !")
                time.sleep(24)
            else:
                print(f"❌ Récolte échouée: {reponse}")
                time.sleep(5)
        else:
            print("💰 En orbite de la base. Dépôt des ressources...")
            succes, reponse = api.envoyer_ordre(token, VAISSEAU_ID, "DEPOSER", cible_x, cible_y)
            if succes:
                print("✅ Ressources déposées !")
                time.sleep(24)
            else:
                print(f"❌ Dépôt échoué: {reponse}")
                time.sleep(5)
    else:
        # --- NAVIGATION RÉSILIENTE ---
        print(f"🎯 Navigation vers ({cible_x}, {cible_y})...")
        essayer_deplacement(VAISSEAU_ID, v_x, v_y, cible_x, cible_y)