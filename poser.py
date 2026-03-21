import api
import requests

TOKEN = api.get_token()
TEAM_ID = "b690b256-329c-4e91-905d-b7e0fcbd801c"
MODULE_ID = "0ef06ba7-2a83-4e78-886a-4f889a8f0a91"

headers = {'Authorization': f'Bearer {TOKEN}'}

print("🔍 Recherche de l'ID de la planète Ord Radama...")
# On récupère les infos de l'équipe
resp = requests.get(f"http://37.187.156.222:8080/equipes/{TEAM_ID}", headers=headers).json()

planete_id = None
for p in resp.get('planetes', []):
    if "Ord Radama" in p.get('nom', ''):
        planete_id = p.get('id') or p.get('identifiant')
        break

if planete_id:
    print(f"✅ Ord Radama trouvée ! ID: {planete_id}")
    url = f"http://37.187.156.222:8080/equipes/{TEAM_ID}/module/{MODULE_ID}/poser"
    body = {
      "idModule": MODULE_ID,
      "idPlanete": planete_id
    }
    
    print("🛡️ Installation du bouclier sur Ord Radama (Requete PUT)...")
    res = requests.put(url, headers=headers, json=body)
    
    print(f"Status: {res.status_code}")
    print(f"Réponse: {res.text}")
    
    if res.status_code in [200, 201, 204]:
         print("🎉 SUCCÈS ! Ord Radama est maintenant sous haute protection !")
else:
    print("❌ Ord Radama introuvable dans tes planètes.")