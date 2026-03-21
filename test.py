import api

token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()

print(api.get_map(token))