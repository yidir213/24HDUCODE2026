import api

#VAISSEAU_ID = "7c20d020-a9db-4625-bd74-d8e8e7dc2ca4" 

dist = 3

token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()


def print_map_matrix(token, v_x, v_y, dist):
    """Affiche la map en matrice 2D autour d'une position"""
    x_min, x_max = v_x - dist, v_x + dist
    y_min, y_max = v_y - dist, v_y + dist
    
    # Récupérer la map
    map_data = api.get_map(token, f"{x_min},{x_max}", f"{y_min},{y_max}")
    
    if not map_data:
        print("Pas de données")
        return
    
    # Créer un dictionnaire pour accès rapide par coordonnées
    tiles_by_coords = {}
    for tile in map_data:
        key = (tile['coord_x'], tile['coord_y'])
        tiles_by_coords[key] = tile
    
    # Afficher la matrice
    for j in range(y_min, y_max + 1):
        row = ""
        for i in range(x_min, x_max + 1):
            tile = tiles_by_coords.get((i, j))
            if tile and tile['planete']['description'] != 'Ce secteur est bien vide':
                row += 'O '
            else:
                row += '. '
        print(row)

# Utilisation
v_x, v_y = 17,2
dist = 3
print_map_matrix(token, v_x, v_y, dist)