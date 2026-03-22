import api
import navigation
import time
import sys

# --- CONFIGURATION DE L'ESCADRON ---
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"

# ⚠️ REMPLACE CES 3 LIGNES PAR LES VRAIS IDs DE TES 3 CHASSEURS
VAISSEAUX_IDS = [
   
    "5d07c25f-36ae-43c5-85ad-cc5cc3e5c2e4",
    
]


CIBLE = {"nom": "yahya 6", "x": 23, "y": 27}

token = api.get_token()
print(f"⚔️ DÉPLOIEMENT DE L'ESCADRON SUR {CIBLE['nom']} ({CIBLE['x']}, {CIBLE['y']}) ⚔️")

def scanner_planete(cx, cy):
    """Vérifie l'état de la planète une seule fois pour tout l'escadron."""
    try:
        map_data = api.get_map(token, f"{cx},{cx}", f"{cy},{cy}")
        if map_data:
            for case in map_data:
                planete = case.get('planete')
                if planete and planete.get('description') != 'Ce secteur est bien vide':
                    proprio = case.get('proprietaire')
                    proprio_id = proprio.get('idEquipe') if isinstance(proprio, dict) else proprio
                    return planete.get('pointDeVie', 0), proprio_id
    except Exception as e:
        print(f"⚠️ Radar brouillé : {e}")
    return 0, None


# --- BOUCLE DE GUERRE DE L'ESCADRON ---
while True:
    # 1. Le Commandant scanne la cible
    pv_actuel, proprio_actuel = scanner_planete(CIBLE['x'], CIBLE['y'])
    
    if proprio_actuel == TEAM_ID:
        print(f"🏆 VICTOIRE ! {CIBLE['nom']} a été capturée par l'escadron !")
        sys.exit()

    print(f"\n--- 🛰️ NOUVEL ASSAUT | PV de la cible : {pv_actuel} ---")
    
    # 2. Ordres distribués à chaque vaisseau
    for v_id in VAISSEAUX_IDS:
        v = api.get_vaisseau(token, v_id)
        
        if not v or 'positionX' not in v:
            print(f"💀 Vaisseau {v_id[:8]} détruit ou injoignable.")
            continue
            
        curr_x, curr_y = v['positionX'], v['positionY']
        nom_v = v.get('nom', v_id[:8])
        dist = abs(CIBLE['x'] - curr_x) + abs(CIBLE['y'] - curr_y)
        
        # --- SI À PORTÉE DE TIR ---
        if dist == 1:
            if pv_actuel > 0:
                print(f"💥 {nom_v} fait feu sur la cible !")
                success, resp = api.envoyer_ordre(token, v_id, "ATTAQUER", CIBLE['x'], CIBLE['y'])
                # On triche un peu : on réduit virtuellement les PV pour que le 
                # vaisseau suivant sache s'il doit tirer ou conquérir sans rescanner l'API
                if success: pv_actuel -= 10 
                elif "30" in str(resp) or "indisponible" in str(resp).lower():
                    print(f"   ⏳ {nom_v} : Armes en refroidissement...")
            else:
                print(f"🚩 {nom_v} lance les modules de capture !")
                success, resp = api.envoyer_ordre(token, v_id, "CONQUERIR", CIBLE['x'], CIBLE['y'])
                if success or "null" in str(resp).lower():
                    print(f"🎉 {nom_v} a validé la conquête !")
                    break # On sort de la boucle des vaisseaux, c'est gagné !
                elif "30" in str(resp) or "indisponible" in str(resp).lower():
                    print(f"   ⏳ {nom_v} : En attente...")

        # --- SINON, SE DÉPLACER EN FORMATION ---
        else:
            print(f"🚀 {nom_v} en approche (Distance: {dist})")
            voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, CIBLE['x'], CIBLE['y'])
            a_bouge = False
            
            for next_x, next_y in voisins:
                success, resp = api.envoyer_ordre(token, v_id, "DEPLACEMENT", next_x, next_y)
                
                if success:
                    print(f"   ✅ Déplacement vers ({next_x}, {next_y})")
                    a_bouge = True
                    break # Il a bougé, on passe au vaisseau suivant
                elif "30" in str(resp) or "indisponible" in str(resp).lower():
                    print(f"   ⏳ {nom_v} : Moteurs en surchauffe.")
                    a_bouge = True
                    break # Il est en cooldown, on passe au vaisseau suivant
                else:
                    # GESTION DES COLLISIONS : Si la case est occupée (par un autre de nos vaisseaux par ex),
                    # la boucle 'for' va essayer la case voisine suivante automatiquement !
                    print(f"   🚧 Obstacle en ({next_x}, {next_y}), calcul déviation...")
            
            if not a_bouge:
                print(f"   🧱 {nom_v} est totalement bloqué.")

    # 3. Fin du tour de l'escadron
    print("⏱️ Fin des manœuvres. L'escadron patiente 15s...")
    time.sleep(15)