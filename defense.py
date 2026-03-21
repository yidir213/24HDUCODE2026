import api
import requests

URL_API = "http://37.187.156.222:8080"
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"

token = api.get_token()
headers = {'Authorization': f'Bearer {token}'}

print("🏦 --- MINISTÈRE DE L'ÉCONOMIE ET DE LA DÉFENSE --- 🏦\n")

# 1. Vérification du compte en banque et des points
resp_equipes = requests.get(f"{URL_API}/equipes", headers=headers).json()
mon_equipe = next(eq for eq in resp_equipes if eq['idEquipe'] == TEAM_ID)

credits = 0
points = 0
for r in mon_equipe.get('ressources', []):
    nom_ressource = r.get('ressource', {}).get('nom', '').upper()
    if nom_ressource == 'CREDIT':
        credits = r.get('quantite', 0)
    elif nom_ressource == 'POINT':
        points = r.get('quantite', 0)

print(f"💰 Crédits disponibles : {credits}")
print(f"🏆 Score actuel : {points} points")
print("-" * 50)

# 2. Recherche et Achat de Défense
print("🔍 Recherche de systèmes de défense sur le marché...")
offres = requests.get(f"{URL_API}/market/offres", headers=headers).json()

# On filtre pour ne garder que les modules de type DEFENSE_PLANETAIRE
offres_defense = [o for o in offres if o.get('typeObjet') == 'MODULE' and o.get('module', {}).get('paramModule', {}).get('typeModule') == 'DEFENSE_PLANETAIRE']

if offres_defense:
    # On trie du moins cher au plus cher
    offres_defense.sort(key=lambda x: x['prix'])
    meilleure_offre = offres_defense[0]
    prix = meilleure_offre['prix']
    id_offre = meilleure_offre['idOffre']
    
    print(f"🛡️ Bouclier planétaire trouvé à {prix} crédits ! (Offre: {id_offre})")
    
    if credits >= prix:
        print("🛒 Achat en cours...")
        # Achat de l'offre
        resp_achat = requests.get(f"{URL_API}/market/offres/{id_offre}", headers=headers)
        if resp_achat.status_code in [200, 201]:
            print("✅ ACHAT RÉUSSI ! Le module est dans ton inventaire d'équipe.")
            print("💡 Pour l'installer, envoie un vaisseau sur ta base et utilise l'action 'CONSTRUIRE' avec l'ID du module.")
        else:
            print(f"❌ Erreur lors de l'achat : {resp_achat.text}")
    else:
        print(f"⚠️ Fonds insuffisants. Il te manque {prix - credits} crédits. Laisse le bot mineur travailler !")
else:
    print("❌ Aucune défense en vente sur le marché actuellement.")