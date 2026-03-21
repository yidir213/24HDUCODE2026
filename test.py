import api

#VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" 

token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()


print(api.get_info_equipe(token))