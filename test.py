import api
import navigation
import time

# --- CONFIGURATION ---
VAISSEAU_ID = "84999b37-440d-420c-b294-fbae97b2eb91"

def closest():
    v_x, v_y = 20,33
    dist = 4

    var = api.get_map(token, f"{v_x-dist},{v_x+dist}",f"{v_y-dist},{v_y+dist}")
    mini = (0,0)
    for i in var:
        if i['planete']['mineraiDisponible'] != 0:
            if max(abs(v_x - i['planete']['coord_x']), abs(v_y - i['planete']['coord_y'])) < max(abs(v_x - mini[0]), abs(v_y - mini[1])):
                mini = i['planete']['coord_x'],i['planete']['coord_y']
    print(mini)
    return mini

# --- INITIALISATION ---
token = api.get_token()
print("⚔️ DÉMARRAGE DU BOMBARDEMENT INTELLIGENT ⚔️")


# --- FONCTIONS UTILITAIRES ---

def get_position_vaisseau():
    v = api.get_vaisseau(token, VAISSEAU_ID)
    if not v:
        time.sleep(5)   
        return None
    return v['positionX'], v['positionY']


def scanner_pv(cible):
    x_str = f"{cible[0]},{cible[0]}"
    y_str = f"{cible[1]},{cible[1]}"

    try:
        map_data = api.get_map(token, x_str, y_str)
        for case in map_data:
            if 'planete' in case and case['planete']['description'] != 'Ce secteur est bien vide':
                return case['planete'].get('pointDeVie', 0)
    except Exception as e:
        print(f"⚠️ Radar brouillé : {e}")

    return 0


def attaquer(cible):
    print("🎯 Feu ! (ATTAQUER)")
    success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "ATTAQUER", cible[0], cible[1])
    print(resp)
    if success:
        print("💥 Frappe réussie !")
    else:
        if "indisponible" in str(resp).lower() or "30" in str(resp):
            print("⏳ Armes en cooldown...")
        else:
            print(f"⚠️ Erreur attaque : {resp}")

    time.sleep(15)


def conquerir(cible):
    print("🏴 Tentative de capture (CONQUERIR)...")
    success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "CONQUERIR", cible[0], cible[1])

    if success:
        print(f"🏆 capturée ! (+500 pts)")
        time.sleep(15)
        return True
    else:
        print(f"❌ Échec : {resp}")
        time.sleep(15)
        return "indisponible" in str(resp).lower()


def deplacer_vers_cible(curr_x, curr_y, cible):
    voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible[0], cible[1])

    for next_x, next_y in voisins:
        print(f"🛰️ Déplacement vers ({next_x}, {next_y})...")
        success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)

        if success:
            print("✅ Déplacement réussi.")
            time.sleep(5)
            return

        if "indisponible" in str(resp).lower():
            print("⏳ Cooldown actif.")
            time.sleep(15)
            return

        print(f"🧱 Obstacle en ({next_x}, {next_y})")


# --- BOUCLE PRINCIPALE ---



while True:
    cible = closest()
    pos = get_position_vaisseau()
    if not pos:
        continue

    curr_x, curr_y = pos

    # --- SI À PORTÉE ---
    if navigation.est_adjacent(curr_x, curr_y, cible[0], cible[1]):
        pv = scanner_pv(cible)
        print(f"❤️ PV actuels : {pv}")

        if pv > 0:
            attaquer(cible)
        else:
            if conquerir(cible):
                break  # planète capturée → suivante
            else:
                break  # erreur non cooldown → on passe

    # --- SINON SE DÉPLACER ---
    else:
        deplacer_vers_cible(curr_x, curr_y, cible)