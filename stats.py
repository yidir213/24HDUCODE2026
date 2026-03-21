import api
import requests

URL_API = "http://37.187.156.222:8080"

print("📡 Connexion au centre de renseignement galactique...")
token = api.get_token()

if token:
    headers = {'Authorization': f'Bearer {token}'}
    
    # On récupère TOUTES les équipes d'un coup
    reponse = requests.get(f"{URL_API}/equipes", headers=headers)
    
    if reponse.status_code == 200:
        equipes = reponse.json()
        
        classement = []
        
        # On analyse chaque équipe
        for equipe in equipes:
            nom_equipe = equipe.get('nom', 'Inconnu')
            
            # 1. Chercher les points dans les ressources
            points = 0
            for ressource_data in equipe.get('ressources', []):
                # On cherche la ressource dont le nom est "POINT"
                if ressource_data.get('ressource', {}).get('nom') == 'POINT':
                    points = ressource_data.get('quantite', 0)
                    break
            
            # 2. Chercher les planètes contrôlées
            planetes = equipe.get('planetes', [])
            noms_planetes = [p.get('nom') for p in planetes]
            
            # On stocke tout ça pour le tri
            classement.append({
                'nom': nom_equipe,
                'points': points,
                'nb_planetes': len(planetes),
                'noms_planetes': noms_planetes
            })
            
        # On trie la liste du plus grand nombre de points au plus petit
        classement.sort(key=lambda x: x['points'], reverse=True)
        
        # --- AFFICHAGE ---
        print("\n🏆 --- CLASSEMENT ACTUEL DES 24H DU CODE --- 🏆")
        for index, data in enumerate(classement):
            position = index + 1
            # Affichage de base
            print(f"#{position} | {data['nom']} : {data['points']} points")
            
            # Si l'équipe a des planètes, on les affiche
            if data['nb_planetes'] > 0:
                print(f"      🌍 Planètes contrôlées ({data['nb_planetes']}) : {', '.join(data['noms_planetes'])}")
            print("-" * 50)
            
    else:
        print("❌ Erreur lors de la récupération des données :", reponse.text)
else:
    print("❌ Impossible de récupérer le token.")