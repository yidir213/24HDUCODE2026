import api
import navigation
import time

# --- CONFIGURATION ---
VAISSEAU_ID = "217a0f90-e8c8-4c76-8d37-6d8c11d4081f"

CIBLES = [
     {"nom": "yahya 6", "x": 33, "y":29},
      {"nom": "yahya 6", "x": 35, "y":29},
       {"nom": "yahya 6", "x": 35, "y":30},
        {"nom": "yahya 6", "x": 34, "y":31},
]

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
    print(f"📡 Scan radar de {cible['nom']}...")
    x_str = f"{cible['x']},{cible['x']}"
    y_str = f"{cible['y']},{cible['y']}"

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
    success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "ATTAQUER", cible['x'], cible['y'])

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
    success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "CONQUERIR", cible['x'], cible['y'])

    if success:
        print(f"🏆 {cible['nom']} capturée ! (+500 pts)")
        time.sleep(15)
        return True
    else:
        print(f"❌ Échec : {resp}")
        time.sleep(15)
        return "indisponible" in str(resp).lower()


def deplacer_vers_cible(curr_x, curr_y, cible):
    voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible['x'], cible['y'])

    for next_x, next_y in voisins:
        print(f"🛰️ Déplacement vers ({next_x}, {next_y})...")
        success, resp = api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", next_x, next_y)

        if success:
            print("✅ Déplacement réussi.")
            time.sleep(15)
            return

        if "indisponible" in str(resp).lower():
            print("⏳ Cooldown actif.")
            time.sleep(15)
            return

        print(f"🧱 Obstacle en ({next_x}, {next_y})")


# --- BOUCLE PRINCIPALE ---

for cible in CIBLES:
    print(f"\n🚀 CIBLE : {cible['nom']} ({cible['x']}, {cible['y']})")

    while True:
        pos = get_position_vaisseau()
        if not pos:
            continue

        curr_x, curr_y = pos

        # --- SI À PORTÉE ---
        if navigation.est_adjacent(curr_x, curr_y, cible['x'], cible['y']):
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