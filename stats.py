import requests
import api

URL_API = "http://37.187.156.222:8080"

print("📡 Connexion au centre de renseignement galactique...")
token = api.get_token()

if token:
    headers = {'Authorization': f'Bearer {token}'}
    
    # On récupère TOUTES les équipes d'un coup grâce à l'endpoint /equipes
    reponse = requests.get(f"{URL_API}/equipes", headers=headers)
    
    if reponse.status_code == 200:
        equipes = reponse.json()
        
        classement = []
        
        # On analyse chaque équipe
        for equipe in equipes:
            nom_equipe = equipe.get('nom', 'Inconnu')
            
            # On cherche les points, crédits et vaisseaux dans les ressources
            points = 0
            credits = 0
            vaisseaux = 0
            
            for ressource_data in equipe.get('ressources', []):
                nom_res = ressource_data.get('ressource', {}).get('nom')
                if nom_res == 'POINT':
                    points = ressource_data.get('quantite', 0)
                elif nom_res == 'CREDIT':
                    credits = ressource_data.get('quantite', 0)
                elif nom_res == 'VAISSEAU':
                    vaisseaux = ressource_data.get('quantite', 0)
            
            # 2. Chercher les planètes contrôlées
            planetes = equipe.get('planetes', [])
            noms_planetes = [p.get('nom') for p in planetes]
            
            # On stocke tout ça pour le tri
            classement.append({
                'nom': nom_equipe,
                'points': points,
                'credits': credits,
                'vaisseaux': vaisseaux,
                'nb_planetes': len(planetes),
                'noms_planetes': noms_planetes
            })
            
        # On trie la liste du plus grand nombre de points au plus petit
        classement.sort(key=lambda x: x['points'], reverse=True)
        
        # --- AFFICHAGE ---
        print("\n" + "="*70)
        print("🏆 --- CLASSEMENT ACTUEL DES 24H DU CODE --- 🏆".center(70))
        print("="*70)
        print(f"{'#':<3} | {'Nom Equipe':<25} | {'Points':<8} | {'Credits':<8} | {'Vaisseaux':<9}")
        print("-" * 70)
        
        for index, data in enumerate(classement):
            position = index + 1
            
            # Affichage en colonne pour que ça soit propre
            prefix = "👉 " if "Sudo Win" in data['nom'] else "   "
            print(f"{prefix}{position:<2} | {data['nom']:<25} | {data['points']:<8} | {data['credits']:<8} | {data['vaisseaux']:<9}")
            
            # Options: afficher les planètes contrôlées
            if data['nb_planetes'] > 0:
                print(f"      🌍 Planètes ({data['nb_planetes']}) : {', '.join(data['noms_planetes'])}")
            print("-" * 70)
            
    else:
        print("❌ Erreur lors de la récupération des données :", reponse.text)
else:
    print("❌ Impossible de récupérer le token.")
