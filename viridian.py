import api
import test
import time

VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" # Ton Chasseur 0
CIBLE_X = 15
CIBLE_Y = 0

print("Initialisation du bot de conquête...")
token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()

print(test.get_map(token, "0,10", "20,30"))