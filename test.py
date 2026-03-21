import api
import navigation
import time

token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()
# --- CONFIGURATION ---
VAISSEAU_ID = "bff4ce7e-4db9-4331-9fdd-11107c614404" # On va utiliser ton Chasseur 1 pour miner !

print(api.envoyer_ordre(token, VAISSEAU_ID, "DEPLACEMENT", 8, 5))
