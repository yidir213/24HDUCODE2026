def est_adjacent(x1, y1, x2, y2):
    """Vérifie si on est à côté (les 8 cases autour de nous incluses)."""
    return max(abs(x1 - x2), abs(y1 - y2)) == 1

def obtenir_voisins_possibles(v_x, v_y, cible_x, cible_y):
    """Retourne les 8 cases autour, triées intelligemment vers la cible."""
    voisins = []
    
    mouvements = [
        (0, 1), (0, -1), (1, 0), (-1, 0),
        (1, 1), (1, -1), (-1, 1), (-1, -1)
    ]
    
    for dx, dy in mouvements:
        nx, ny = v_x + dx, v_y + dy
        
        # 🚀 CORRECTION ICI : On repousse la frontière invisible à 999 
        # (Modifie selon la vraie taille de la carte si tu la connais)
        if 0 <= nx <= 999 and 0 <= ny <= 999:
            
            # Distance à vol d'oiseau
            dist_vol_oiseau = (nx - cible_x)**2 + (ny - cible_y)**2
            voisins.append((dist_vol_oiseau, nx, ny))
            
    voisins.sort() 
    return [(x, y) for dist, x, y in voisins]