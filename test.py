import api
import navigation
import time

token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()
# --- CONFIGURATION ---
VAISSEAU_ID = " 84999b37-440d-420c-b294-fbae97b2eb91" # On va utiliser ton Chasseur 1 pour miner !

print(api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", 9, 7))
