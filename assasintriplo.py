import api
import navigation
import time
import sys
import random

# --- CONFIGURATION EXACTE ---
MES_VAISSEAUX_IDS = [
     "0ba18a48-08ec-489d-9e5d-48f30c0037cc", 
    "5d07c25f-36ae-43c5-85ad-cc5cc3e5c2e4",
    "0ba18a48-08ec-489d-9e5d-48f30c0037cc"
]

CIBLE_ENNEMI_ID = "a5cca3bc-8663-4a29-a500-508cc3e8a45c"

token = api.get_token()
print(f"🐺 ESCADRON DÉPLOYÉ : Traque exclusive de l'ID {CIBLE_ENNEMI_ID[:8]}... 🐺")

# 🧠 MÉMOIRE COLLECTIVE
cases_interdites = set()

# 🎯 INFO DES SERVICES SECRETS : On les envoie directement enquêter là-bas !
derniere_position_connue = (8, 29) 

while True:
    print("\n" + "="*50)
    
    # 1. ÉTAT DE LA MEUTE
    flotte_actuelle = []
    positions_occupees = set()
    
    for v_id in MES_VAISSEAUX_IDS:
        v = api.get_vaisseau(token, v_id)
        if v and v.get('positionX') is not None:
            flotte_actuelle.append(v)
            positions_occupees.add((v['positionX'], v['positionY']))
            
    if not flotte_actuelle:
        print("💀 L'escadron entier a été décimé. Pause de 30s...")
        time.sleep(15)
        continue

    # 2. RADAR PARTAGÉ (Taille Réduite & Sécurisée)
    cible_trouvee = False
    
    for v in flotte_actuelle:
        if cible_trouvee: break 
        
        cx, cy = v['positionX'], v['positionY']
        try:
            # Rayon de 7 (Une grille de 15x15 est beaucoup mieux acceptée par les serveurs)
            rayon = 7
            zone_data = api.get_map(token, f"{max(0, cx - rayon)},{cx + rayon}", f"{max(0, cy - rayon)},{cy + rayon}")
            
            if zone_data:
                for case in zone_data:
                    v_autre = case.get('vaisseau')
                    if v_autre and v_autre.get('idVaisseau') == CIBLE_ENNEMI_ID:
                        if v_autre.get('pointDeVie', 0) > 0:
                            # ON A TROUVÉ LA CIBLE ! On met à jour la mémoire.
                            derniere_position_connue = (case.get('coord_x'), case.get('coord_y'))
                            cible_trouvee = True
                            print(f"🚨 CONTACT RADAR par {v.get('nom', v_id[:4])} en {derniere_position_connue} ! (HP: {v_autre.get('pointDeVie')})")
                        else:
                            print("💀 LA CIBLE EST DÉTRUITE ! L'ESCADRON A GAGNÉ !")
                            sys.exit()
                        break
        except Exception as e:
            # Maintenant, si le serveur bloque, tu le verras !
            print(f"⚠️ Erreur Radar pour {v.get('nom', 'Vaisseau')} : {e}")

    # Gestion de la perte de signal
    if not cible_trouvee:
        if derniere_position_connue:
            print(f"👻 Signal perdu... L'escadron fonce vers la dernière position connue : {derniere_position_connue}")
        else:
            print("📡 Aucun signal. Dispersion en mode PATROUILLE.")

    # 3. ORDRES D'ASSAUT POUR CHAQUE VAISSEAU
    for v in flotte_actuelle:
        v_id = v['idVaisseau']
        curr_x, curr_y = v['positionX'], v['positionY']
        nom = v.get('nom', v_id[:6])
        
        # --- MODE RECHERCHE / PATROUILLE ---
        if derniere_position_connue is None:
            # On les envoie loin (saut de 10 cases) pour vraiment explorer
            patrouille_x = max(0, min(99, curr_x + random.choice([-10, 10])))
            patrouille_y = max(0, min(99, curr_y + random.choice([-10, 10])))
            
            voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, patrouille_x, patrouille_y)
            a_bouge = False
            
            for nx, ny in voisins:
                if (nx, ny) in cases_interdites or (nx, ny) in positions_occupees: continue
                
                success, resp = api.envoyer_ordre(token, v_id, "DEPLACEMENT", nx, ny)
                if success:
                    print(f"   🔍 {nom} patrouille loin vers ({nx}, {ny})")
                    positions_occupees.remove((curr_x, curr_y))
                    positions_occupees.add((nx, ny))
                    a_bouge = True
                    break
                elif "indisponible" in str(resp).lower() or "30" in str(resp):
                    print(f"   ⏳ {nom} : Moteurs en refroidissement.")
                    a_bouge = True
                    break
            
            if not a_bouge:
                print(f"   🧱 {nom} attend de nouveaux ordres.")
            continue 

        # --- MODE TRAQUE (On a une position connue) ---
        cible_x, cible_y = derniere_position_connue
        dist = max(abs(cible_x - curr_x), abs(cible_y - curr_y))
        
        print(f"📍 {nom} en ({curr_x}, {curr_y}) | Dist cible: {dist} | HP: {v.get('pointDeVie')}")

        if dist == 0 and not cible_trouvee:
            print(f"   🔎 {nom} a atteint le secteur {derniere_position_connue}, mais la cible a fui ! Reprise de la patrouille.")
            derniere_position_connue = None 
            continue

        # --- TIRER ---
        if dist == 1:
            print(f"   💥 {nom} a verrouillé la cible ! FEU !")
            success, resp = api.envoyer_ordre(token, v_id, "ATTAQUER", cible_x, cible_y)
            if not success:
                if "indisponible" in str(resp).lower() or "30" in str(resp):
                    print(f"   ⏳ {nom} : Armes en refroidissement.")
                else:
                    print(f"   ⚠️ {nom} Erreur tir : {resp}")

        # --- SE DÉPLACER ---
        elif dist > 1:
            voisins = navigation.obtenir_voisins_possibles(curr_x, curr_y, cible_x, cible_y)
            a_bouge = False
            
            for nx, ny in voisins:
                if (nx, ny) in cases_interdites or (nx, ny) in positions_occupees:
                    continue 

                success, resp = api.envoyer_ordre(token, v_id, "DEPLACEMENT", nx, ny)
                
                if success:
                    print(f"   🚀 {nom} avance en ({nx}, {ny})")
                    positions_occupees.remove((curr_x, curr_y))
                    positions_occupees.add((nx, ny))
                    a_bouge = True
                    break
                else:
                    resp_str = str(resp).lower()
                    if "capitale" in resp_str or "obstacle" in resp_str or "inaccessible" in resp_str:
                        print(f"   🚫 {nom} a détecté un obstacle en ({nx}, {ny}). Mémorisation !")
                        cases_interdites.add((nx, ny))
                    elif "30" in resp_str or "indisponible" in resp_str:
                        print(f"   ⏳ {nom} : Moteurs en refroidissement.")
                        a_bouge = True
                        break 
                        
            if not a_bouge:
                print(f"   🧱 {nom} est bloqué ou cherche une ouverture...")

        # --- RECULER ---
        else:
            print(f"   ⚠️ {nom} est SUR l'ennemi ! Manœuvre de recul tactique !")
            recul_x = curr_x + 1
            api.envoyer_ordre(token, v_id, "DEPLACEMENT", recul_x, curr_y)

    # 4. FIN DU TOUR
    print("\n⏱️ Fin des manœuvres. L'escadron recharge (15s)...")
    time.sleep(15)