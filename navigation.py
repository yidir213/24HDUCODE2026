def est_adjacent(x1, y1, x2, y2):
    """Vérifie si deux cases sont à côté l'une de l'autre (diagonales comprises)"""
    return abs(x1 - x2) <= 1 and abs(y1 - y2) <= 1

def obtenir_voisins_possibles(v_x, v_y, cible_x, cible_y):
    """Retourne les 8 cases autour, triées par ordre de proximité avec la cible"""
    voisins = []
    for dx in [-1, 0, 1]:
        for dy in [-1, 0, 1]:
            if dx == 0 and dy == 0:
                continue # On ne surplace pas
            nx, ny = v_x + dx, v_y + dy
            # On calcule la distance avec la cible pour prioriser les meilleures cases
            distance = abs(nx - cible_x) + abs(ny - cible_y)
            voisins.append((distance, nx, ny))
            
    # Trie la liste : la distance la plus petite en premier !
    voisins.sort() 
    return [(x, y) for distance, x, y in voisins]