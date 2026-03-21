import api

#VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" 

dist = 3

token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()


#vaisseau = api.get_vaisseau(token, VAISSEAU_ID)
#v_x, v_y = vaisseau['positionX'], vaisseau['positionY']
v_x, v_y = 17,2

var = api.get_map(token, f"{v_x-dist},{v_x+dist}",f"{v_y-dist},{v_y+dist}")

for i in var:
    if i['planete']['description'] !=  'Ce secteur est bien vide':
        print("--------------------------------------------------------------")
        print(i)
        
