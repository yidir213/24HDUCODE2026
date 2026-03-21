import time
import os
from api import get_team, get_ships, get_map

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def display_map(map_data, ships=None):
    """Affiche une représentation ASCII de la map."""
    if not map_data:
        print("  Aucune donnée de map disponible.")
        return
    
    # Déterminer les bornes
    xs = [c.get('coord_x', 0) for c in map_data if c.get('coord_x') is not None]
    ys = [c.get('coord_y', 0) for c in map_data if c.get('coord_y') is not None]
    if not xs or not ys:
        print("  Map vide.")
        return
    
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    
    # Indexer les cases par coordonnées
    grid = {}
    for case in map_data:
        cx, cy = case.get('coord_x'), case.get('coord_y')
        if cx is not None and cy is not None:
            grid[(cx, cy)] = case
    
    # Collecter les positions de nos vaisseaux
    our_ship_positions = {}
    if ships:
        for s in ships:
            sx, sy = s.get('positionX'), s.get('positionY')
            if sx is not None and sy is not None:
                our_ship_positions[(sx, sy)] = s
    
    # Légende
    print("  Légende: 🚀=Notre vaisseau  🪐=Planète  ⭐=Astéroïdes  ⬛=Vide  🌀=Trou  👾=Vaisseau ennemi")
    
    # En-tête X
    header = "     "
    for x in range(min_x, max_x + 1):
        header += f"{x:>3}"
    print(header)
    
    for y in range(min_y, max_y + 1):
        row = f"{y:>3}  "
        for x in range(min_x, max_x + 1):
            case = grid.get((x, y))
            if (x, y) in our_ship_positions:
                row += " 🚀"
            elif case and case.get('vaisseau'):
                row += " 👾"
            elif case and case.get('planete'):
                planete = case['planete']
                type_planete = planete.get('typePlanete', '')
                if type_planete == 'CHAMPS_ASTEROIDES':
                    row += " ⭐"
                elif type_planete == 'TROU_DE_VER':
                    row += " 🌀"
                elif type_planete == 'TROU_NOIR':
                    row += " 🕳️"
                elif type_planete in ('TELLURIQUE', 'GAZEUSE'):
                    row += " 🪐"
                elif type_planete == 'VIDE':
                    row += " ⬛"
                else:
                    row += " 🪐"
            else:
                row += "  ."
        print(row)

def start_monitor(refresh_rate=5, map_range=10):
    """Lance le monitor en boucle avec affichage de l'état + map."""
    while True:
        try:
            team = get_team()
            ships = get_ships()
            
            clear_console()
            print("════════════════ MONITOR ════════════════")
            if team:
                ressources = team.get('ressources', [])
                if isinstance(ressources, list):
                    for r in ressources:
                        nom = r.get('ressource', {}).get('nom', '?')
                        qty = r.get('quantite', 0)
                        print(f"  {nom}: {qty}")
                else:
                    print(f"  Ressources: {ressources}")
                    
            print("\n════════════════ VAISSEAUX ════════════════")
            if ships:
                for ship in ships:
                    s_id = str(ship.get('idVaisseau', 'UNKNOWN'))[:8]
                    nom = ship.get('nom', '?')
                    x = ship.get('positionX', '?')
                    y = ship.get('positionY', '?')
                    minerai = ship.get('mineraiTransporte', 0)
                    cd = ship.get('dateProchaineAction', 'N/A')
                    pv = ship.get('pointDeVie', '?')
                    
                    print(f"  [{s_id}] {nom} | Pos:({x},{y}) | Min:{minerai} | PV:{pv} | CD:{cd}")
            else:
                print("  Aucun vaisseau ou erreur de récupération.")
            
            # Afficher la map autour de nos vaisseaux
            if ships:
                # Calculer la zone à afficher (centrée sur nos vaisseaux)
                ship_xs = [s.get('positionX', 0) for s in ships if s.get('positionX') is not None]
                ship_ys = [s.get('positionY', 0) for s in ships if s.get('positionY') is not None]
                
                if ship_xs and ship_ys:
                    center_x = sum(ship_xs) // len(ship_xs)
                    center_y = sum(ship_ys) // len(ship_ys)
                    
                    x_start = max(0, center_x - map_range)
                    x_end = center_x + map_range
                    y_start = max(0, center_y - map_range)
                    y_end = center_y + map_range
                    
                    print(f"\n════════════════ MAP ({x_start},{y_start})-({x_end},{y_end}) ════════════════")
                    map_data = get_map(x_range=f"{x_start},{x_end}", y_range=f"{y_start},{y_end}")
                    display_map(map_data, ships)
                    
            print(f"\nProchaine actualisation dans {refresh_rate}s...")
            
        except Exception as e:
            print(f"Monitor error: {e}")
            import traceback
            traceback.print_exc()
            
        time.sleep(refresh_rate)

if __name__ == "__main__":
    start_monitor()
