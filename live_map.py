import http.server
import socketserver
import threading
import json
import time
import requests
import webbrowser
import api
import os

URL_API = "http://37.187.156.222:8080"
latest_data = {"planetes": {}, "vaisseaux": [], "couleurs": {}}

def fetch_data_loop():
    global latest_data
    while True:
        try:
            token = api.get_token()
            headers = {'Authorization': f'Bearer {token}'}
            
            # Fetch equipes
            eq_resp = requests.get(f"{URL_API}/equipes", headers=headers, timeout=5)
            equipes = eq_resp.json() if eq_resp.status_code == 200 else []
            
            # Colors
            colors = ["#FF5733", "#33FF57", "#3357FF", "#FF33F5", "#F5FF33", "#33FFF5", "#FFA833", "#A833FF", "#FF3333", "#33FFA8", "#FFFFFF"]
            equipes_dict = {}
            planet_owners = {}
            for i, e in enumerate(equipes):
                e_id = e.get("idEquipe")
                equipes_dict[e_id] = {"nom": e.get("nom", "Inconnu"), "couleur": colors[i % len(colors)]}
                for p in e.get("planetes", []):
                    px, py = p.get('coord_x'), p.get('coord_y')
                    if px is not None and py is not None:
                        planet_owners[f"{px}-{py}"] = e_id
            
            # Fetch Map
            full_cases = []
            ranges = [(0, 17), (18, 35), (36, 53), (54, 58)]
            for xr in ranges:
                for yr in ranges:
                    url_map = f"{URL_API}/monde/map?x_range={xr[0]},{xr[1]}&y_range={yr[0]},{yr[1]}"
                    try:
                        resp = requests.get(url_map, headers=headers, timeout=5)
                        if resp.status_code == 200:
                            full_cases.extend(resp.json())
                    except:
                        pass
                    
            planetes_data = {}
            vaisseaux_data = []
            
            for case in full_cases:
                x, y = case.get("coord_x"), case.get("coord_y")
                if x is None or y is None: continue
                pKey = f"{x}-{y}"
                planete = case.get("planete")
                vaisseau = case.get("vaisseau")
                
                if planete:
                    p_id = planet_owners.get(pKey)
                    if not p_id:
                        prop = case.get("proprietaire")
                        p_id = prop.get("idEquipe") if isinstance(prop, dict) else prop
                    
                    nom = "Aucun (Neutre)"
                    coul = "#888888"
                    if p_id and p_id in equipes_dict:
                        nom = equipes_dict[p_id]["nom"]
                        coul = equipes_dict[p_id]["couleur"]
                        
                    planetes_data[pKey] = {
                        "nom": planete.get("nom", "Planète"), "equipe": nom, "couleur": coul,
                        "minerai": planete.get("mineraiDisponible", 0), "pv": planete.get("pointDeVie", 0),
                        "type": planete.get("typePlanete", "INCONNU")
                    }
                
                if vaisseau:
                    prop = vaisseau.get("proprietaire")
                    p_id = prop.get("idEquipe") if isinstance(prop, dict) else prop
                    nom = "Équipe Inconnue / PNJs"
                    coul = "#FFFFFF"
                    if p_id and p_id in equipes_dict:
                        nom = equipes_dict[p_id]["nom"]
                        coul = equipes_dict[p_id]["couleur"]
                        
                    vaisseaux_data.append({
                        "nom": vaisseau.get("nom", "V"), "equipe": nom, "couleur": coul,
                        "x": x, "y": y, "minerai": vaisseau.get("mineraiTransporte", 0)
                    })
                    
            latest_data = {
                "planetes": planetes_data,
                "vaisseaux": vaisseaux_data,
                "couleurs": equipes_dict
            }
        except Exception as e:
            pass # Silently handle intermittent errors during updates
        
        # Le refresh backend prend ~3-4 secondes. On attend 2 secondes avant de recommencer
        time.sleep(2)


html_template = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Live Monitor Galactique - 24H du Code</title>
    <style>
        body { background-color: #0b0c10; color: #c5c6c7; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; display: flex; flex-direction: column; align-items: center; margin: 0; padding: 20px;}
        h1 { color: #66fcf1; margin-bottom: 5px;}
        #status { color: #45a29e; margin-bottom: 15px; font-weight: bold;}
        .map-container { display: grid; grid-template-columns: repeat(58, 15px); grid-template-rows: repeat(58, 15px); gap: 1px; background-color: #1f2833; padding: 10px; border-radius: 8px; position: relative; box-shadow: 0 0 20px rgba(102, 252, 241, 0.2); }
        .cell { width: 15px; height: 15px; background-color: #2b3540; position: relative; cursor: crosshair; transition: background-color 0.2s;}
        .cell:hover { background-color: #45a29e; }
        .planet { width: 100%; height: 100%; border-radius: 50%; box-sizing: border-box; box-shadow: inset -2px -2px 5px rgba(0,0,0,0.5);}
        .asteroid { width: 100%; height: 100%; border-radius: 20%; background-color: #A9A9A9; border: 1px solid #FFF;}
        .ship { position: absolute; top: -5px; left: -5px; width: 0; height: 0; border-left: 8px solid transparent; border-right: 8px solid transparent; border-bottom: 12px solid white; z-index: 10; pointer-events: none; filter: drop-shadow(0px 2px 2px rgba(0,0,0,0.8)); }
        .tooltip { position: absolute; background: rgba(11, 12, 16, 0.95); border: 1px solid #66fcf1; padding: 12px; border-radius: 5px; color: white; display: none; z-index: 100; pointer-events: none; font-size: 13px; white-space: nowrap; box-shadow: 0 4px 8px rgba(0,0,0,0.5); line-height: 1.4;}
        .legend { display: flex; flex-wrap: wrap; max-width: 900px; margin-top: 20px; gap: 15px; justify-content: center;}
        .legend-item { display: flex; align-items: center; gap: 5px; font-size: 14px;}
        .color-box { width: 15px; height: 15px; border-radius: 50%; box-shadow: inset -1px -1px 2px rgba(0,0,0,0.5);}
    </style>
</head>
<body>
    <h1>🚀 Radar Central : Live Map</h1>
    <div id="status">🔴 Initialisation du radar...</div>
    <div class="map-container" id="grid"></div>
    <div class="tooltip" id="tooltip"></div>
    <h2>Factions Reconnues</h2>
    <div class="legend" id="legend"></div>
    
    <script>
        const grid = document.getElementById('grid');
        const tooltip = document.getElementById('tooltip');
        const legend = document.getElementById('legend');
        
        const cells = {};
        for (let y = 0; y < 58; y++) {
            for (let x = 0; x < 58; x++) {
                const cell = document.createElement('div');
                cell.className = 'cell';
                cell.dataset.x = x;
                cell.dataset.y = y;
                
                cell.onmouseover = (e) => {
                    tooltip.innerHTML = cell.dataset.tooltip || `<strong>Vide (${x}, ${y})</strong>`;
                    tooltip.style.display = 'block';
                    tooltip.style.left = (e.pageX + 15) + 'px';
                    tooltip.style.top = (e.pageY + 15) + 'px';
                };
                cell.onmouseout = () => { tooltip.style.display = 'none'; };
                
                grid.appendChild(cell);
                cells[`${x}-${y}`] = cell;
            }
        }
        
        async function updateMap() {
            try {
                const res = await fetch('/api/data');
                const data = await res.json();
                
                if(Object.keys(data.couleurs).length === 0) return; // Wait for initial data
                
                document.getElementById('status').innerText = "🟢 Connecté - " + new Date().toLocaleTimeString();
                
                // Mettre à jour la légende
                legend.innerHTML = '';
                for (const [id, e] of Object.entries(data.couleurs)) {
                    legend.innerHTML += `<div class="legend-item"><div class="color-box" style="background:${e.couleur};"></div><span>${e.nom}</span></div>`;
                }
                legend.innerHTML += `<div class="legend-item"><div class="color-box" style="background:#888888;"></div><span>Neutre</span></div>`;
                legend.innerHTML += `<div class="legend-item"><div class="color-box" style="background:#A9A9A9; border-radius:20%;"></div><span>Astéroïdes</span></div>`;

                // Grouper les vaisseaux par coordonnées pour O(1) l'accès
                const vMap = {};
                for (const v of data.vaisseaux) {
                    const k = `${v.x}-${v.y}`;
                    if (!vMap[k]) vMap[k] = [];
                    vMap[k].push(v);
                }

                // Dessiner
                for (let y = 0; y < 58; y++) {
                    for (let x = 0; x < 58; x++) {
                        const key = `${x}-${y}`;
                        const cell = cells[key];
                        cell.innerHTML = ''; // Nettoyer case
                        let ttip = `<strong>Vide (${x}, ${y})</strong>`;
                        
                        // Planètes
                        const p = data.planetes[key];
                        if (p) {
                            const pDiv = document.createElement('div');
                            if (p.type === "CHAMPS_ASTEROIDES") {
                                pDiv.className = 'asteroid';
                            } else {
                                pDiv.className = 'planet';
                                pDiv.style.backgroundColor = p.couleur;
                            }
                            cell.appendChild(pDiv);
                            ttip = `<strong style="color:${p.couleur}">🪐 ${p.nom} [${p.type}]</strong><br>Équipe: ${p.equipe}<br>Position: (${x}, ${y})<br>PV: ${p.pv}<br>Minerai dispo: ${p.minerai}`;
                        }
                        
                        // Vaisseaux
                        const vHere = vMap[key];
                        if (vHere && vHere.length > 0) {
                            const vLine = vHere.map(v => `<br>🚀 <b>${v.nom}</b> (Equipe: <span style="color:${v.couleur}">${v.equipe}</span>) | Soute: ${v.minerai}`).join('');
                            if(p) ttip += `<hr><div style="margin-top:5px;"><strong>Vaisseaux sur zone:</strong>${vLine}</div>`;
                            else ttip = `<strong>Position: (${x}, ${y})</strong><hr><div style="margin-top:5px;"><strong>Vaisseaux:</strong>${vLine}</div>`;
                            
                            const vDiv = document.createElement('div');
                            vDiv.className = 'ship';
                            vDiv.style.borderBottomColor = vHere[0].couleur;
                            cell.appendChild(vDiv);
                        }
                        
                        cell.dataset.tooltip = ttip;
                    }
                }
            } catch (err) {
                console.error(err);
            }
        }
        
        // Polling chaque 2 secondes
        setInterval(updateMap, 2000);
    </script>
</body>
</html>
"""

class MapHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html_template.encode('utf-8'))
        elif self.path == '/api/data':
            self.send_response(200)
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(latest_data).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
    def log_message(self, format, *args):
        # Désactiver les logs polluants dans le terminal
        pass

if __name__ == '__main__':
    PORT = 8333
    print("📡 Démarrage du moteur de fond (Backend Map Engine)...")
    threading.Thread(target=fetch_data_loop, daemon=True).start()
    
    print("⏳ Attente du premier scan de la galaxie...")
    time.sleep(5) # Laisser le temps de remplir latest_data un peu
    
    print(f"🚀 Serveur LIVE démarré sur http://localhost:{PORT}")
    print("Ferme ce terminal avec Ctrl+C pour arrêter le radar en direct.")
    webbrowser.open(f"http://localhost:{PORT}")
    
    with socketserver.TCPServer(("", PORT), MapHandler) as httpd:
        httpd.serve_forever()
