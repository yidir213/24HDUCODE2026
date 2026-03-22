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
latest_data = {"planetes": {}, "vaisseaux": [], "couleurs": {}, "leaderboard": []}

def fetch_data_loop():
    global latest_data
    while True:
        try:
            token = api.get_token()
            headers = {'Authorization': f'Bearer {token}'}
            
            # Fetch equipes
            eq_resp = requests.get(f"{URL_API}/equipes", headers=headers, timeout=5)
            equipes = eq_resp.json() if eq_resp.status_code == 200 else []
            
            # Colors & Stats computation
            colors = ["#FF5733", "#33FF57", "#3357FF", "#FF33F5", "#F5FF33", "#33FFF5", "#FFA833", "#A833FF", "#FF3333", "#33FFA8", "#FFFFFF"]
            equipes_dict = {}
            equipe_by_name = {}  # nom equipe -> couleur (pour matcher avec proprietaire.nom)
            planet_owners = {}
            leaderboard_data = []
            
            for i, e in enumerate(equipes):
                e_id = e.get("idEquipe")
                nom_equipe = e.get("nom", "Inconnu")
                
                if "Sudo" in nom_equipe and "Win" in nom_equipe:
                    coul = "#00BFFF"  # Bleu Sky
                else:
                    coul = colors[i % len(colors)]
                
                equipes_dict[e_id] = {"nom": nom_equipe, "couleur": coul}
                equipe_by_name[nom_equipe] = coul
                
                # Fetch planet ownership
                for p in e.get("planetes", []):
                    px, py = p.get('coord_x'), p.get('coord_y')
                    if px is not None and py is not None:
                        planet_owners[f"{px}-{py}"] = e_id
                        
                # Extract Stats
                points = 0
                credits = 0
                vaisseaux_compte = 0
                for r_data in e.get('ressources', []):
                    r_nom = r_data.get('ressource', {}).get('nom')
                    if r_nom == 'POINT':
                        points = r_data.get('quantite', 0)
                    elif r_nom == 'CREDIT':
                        credits = r_data.get('quantite', 0)
                    elif r_nom == 'VAISSEAU':
                        vaisseaux_compte = r_data.get('quantite', 0)
                        
                leaderboard_data.append({
                    "nom": nom_equipe,
                    "points": points,
                    "credits": credits,
                    "vaisseaux": vaisseaux_compte,
                    "planetes": 0,
                    "couleur": coul
                })
            
            # Sort leaderboard
            leaderboard_data.sort(key=lambda x: x["points"], reverse=True)
            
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
                
                # IMPORTANT: l'API renvoie TOUJOURS un objet 'planete', même pour l'espace vide.
                # Les cases vides ont description = "Ce secteur est bien vide"
                is_real_planet = False
                type_p = "INCONNU"
                if planete:
                    desc = planete.get("description", "")
                    type_p = planete.get("typePlanete") or planete.get("modelePlanete", {}).get("typePlanete", "INCONNU")
                    if desc != "Ce secteur est bien vide" or type_p == "CHAMPS_ASTEROIDES":
                        is_real_planet = True
                
                if is_real_planet:
                    # L'API map renvoie le proprietaire avec un champ 'nom' (pas d'idEquipe)
                    prop = case.get("proprietaire")
                    proprio_nom = "Aucun (Neutre)"
                    coul = "#888888"
                    
                    if prop and isinstance(prop, dict):
                        p_name = prop.get("nom")
                        if p_name and p_name in equipe_by_name:
                            proprio_nom = p_name
                            coul = equipe_by_name[p_name]
                        
                    planetes_data[pKey] = {
                        "nom": planete.get("nom", "Planète"), "equipe": proprio_nom, "couleur": coul,
                        "minerai": planete.get("mineraiDisponible", 0), "pv": planete.get("pointDeVie", 0),
                        "type": type_p
                    }
                
                if vaisseau:
                    prop = vaisseau.get("proprietaire")
                    v_nom = "PNJs"
                    v_coul = "#FFFFFF"
                    if prop and isinstance(prop, dict):
                        # Essayer par nom d'abord (comme les planètes)
                        v_name = prop.get("nom")
                        if v_name and v_name in equipe_by_name:
                            v_nom = v_name
                            v_coul = equipe_by_name[v_name]
                        else:
                            # Fallback: essayer par idEquipe
                            v_id = prop.get("idEquipe")
                            if v_id and v_id in equipes_dict:
                                v_nom = equipes_dict[v_id]["nom"]
                                v_coul = equipes_dict[v_id]["couleur"]
                    elif isinstance(prop, str):
                        v_id = prop
                        if v_id and v_id in equipes_dict:
                            v_nom = equipes_dict[v_id]["nom"]
                            v_coul = equipes_dict[v_id]["couleur"]
                        
                    vaisseaux_data.append({
                        "id": vaisseau.get("id", vaisseau.get("idVaisseau", vaisseau.get("nom", "V_{}_{}".format(x,y)))),
                        "nom": vaisseau.get("nom", "V"), "equipe": v_nom, "couleur": v_coul,
                        "x": x, "y": y, "minerai": vaisseau.get("mineraiTransporte", 0),
                        "pv": vaisseau.get("pointDeVie", 0)
                    })
                    
            # Recalculate planetes based on map data
            for l in leaderboard_data:
                l["planetes"] = sum(1 for p in planetes_data.values() if p["equipe"] == l["nom"])
                    
            latest_data = {
                "planetes": planetes_data,
                "vaisseaux": vaisseaux_data,
                "couleurs": equipes_dict,
                "leaderboard": leaderboard_data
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
    <title>Live Monitor galactique - 24H du Code</title>
    <style>
        * { box-sizing: border-box; }
        body { background-color: #0b0c10; color: #c5c6c7; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; display: flex; flex-direction: column; align-items: center; margin: 0; padding: 10px; overflow: hidden; height: 100vh; }
        h1 { color: #66fcf1; margin: 5px 0; font-size: 22px;}
        #status { color: #45a29e; margin-bottom: 8px; font-weight: bold; font-size: 13px;}
        
        .dashboard {
            display: flex;
            gap: 15px;
            align-items: flex-start;
            justify-content: center;
            width: 100%;
            flex: 1;
            overflow: hidden;
        }
        
        .map-section {
            display: flex;
            flex-direction: column;
            align-items: center;
            flex: 1;
            overflow: hidden;
            position: relative;
        }
        
        #zoom-info { color: #45a29e; font-size: 12px; margin: 5px 0; }
        
        .map-viewport {
            overflow: hidden;
            cursor: grab;
            border: 2px solid #1f2833;
            border-radius: 8px;
            width: 100%;
            flex: 1;
            position: relative;
        }
        .map-viewport:active { cursor: grabbing; }
        
        .map-container { 
            display: grid; 
            grid-template-columns: repeat(58, 16px); 
            grid-template-rows: repeat(58, 16px); 
            gap: 1px; 
            background-color: #0d1117; 
            padding: 5px; 
            transform-origin: 0 0;
            transition: transform 0.1s ease-out;
        }
        .cell { width: 16px; height: 16px; background-color: #161b22; position: relative; cursor: crosshair; }
        .cell:hover { outline: 2px solid #66fcf1; z-index: 5; }
        .cell.selected { outline: 2px solid #f5d033; z-index: 6; background-color: rgba(245, 208, 51, 0.2); }
        
        /* Planètes colorées par équipe */
        .planet { 
            width: 14px; height: 14px; 
            border-radius: 50%; 
            position: absolute; top: 1px; left: 1px;
            border: 2px solid rgba(255,255,255,0.3);
        }
        .planet-neutral {
            width: 10px; height: 10px;
            border-radius: 50%;
            position: absolute; top: 3px; left: 3px;
            background: #555;
            border: 1px solid #888;
        }
        
        /* Astéroïdes : carrés discrets */
        .asteroid { 
            width: 8px; height: 8px; 
            position: absolute; top: 4px; left: 4px;
            background-color: #8c8c6d;
            border: 1px solid #737359;
            border-radius: 2px;
        }
        
        .ship { 
            position: absolute; top: -3px; left: 1px; 
            width: 0; height: 0; 
            border-left: 7px solid transparent; 
            border-right: 7px solid transparent; 
            border-bottom: 11px solid white; 
            z-index: 10; pointer-events: none; 
            filter: drop-shadow(0px 1px 3px rgba(255,255,255,0.6)); 
        }
        
        /* Traces de déplacement */
        .trail-dot {
            position: absolute;
            width: 6px; height: 6px;
            border-radius: 50%;
            top: 5px; left: 5px;
            pointer-events: none;
            z-index: 4;
        }

        
        .tooltip { 
            position: fixed; 
            background: rgba(11, 12, 16, 0.97); 
            border: 1px solid #66fcf1; 
            padding: 12px; border-radius: 8px; 
            color: white; display: none; z-index: 1000; 
            pointer-events: none; font-size: 13px; 
            white-space: nowrap; 
            box-shadow: 0 8px 32px rgba(0,0,0,0.8); 
            line-height: 1.5;
            max-width: 350px;
        }
        
        /* Sidebar */
        .sidebar {
            width: 380px;
            min-width: 380px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            max-height: calc(100vh - 80px);
            overflow-y: auto;
        }
        .leaderboard {
            background-color: #161b22;
            padding: 15px;
            border-radius: 8px;
            border: 1px solid #30363d;
        }
        .leaderboard h2 {
            color: #66fcf1;
            margin: 0 0 10px 0;
            font-size: 16px;
            text-align: center;
            border-bottom: 1px solid #30363d;
            padding-bottom: 8px;
        }
        table { width: 100%; border-collapse: collapse; color: #c5c6c7; font-size: 13px; }
        th, td { padding: 8px 4px; text-align: left; border-bottom: 1px solid #21262d; }
        th { color: #45a29e; font-size: 11px; text-transform: uppercase; }
        .team-name { display: flex; align-items: center; gap: 6px; font-weight: 600; }
        .team-color-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
        .us-row { background-color: rgba(102, 252, 241, 0.08); }
        
        .legend-box {
            background-color: #161b22;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid #30363d;
        }
        .legend-box h3 { color: #66fcf1; margin: 0 0 8px 0; font-size: 14px; }
        .legend { display: flex; flex-wrap: wrap; gap: 8px; }
        .legend-item { display: flex; align-items: center; gap: 4px; font-size: 12px; }
        .legend-icon { width: 12px; height: 12px; border-radius: 50%; }
        .legend-icon-asteroid { width: 8px; height: 8px; border-radius: 2px; background-color: #8c8c6d; border: 1px solid #737359; }
        .legend-icon-ship { width: 0; height: 0; border-left: 6px solid transparent; border-right: 6px solid transparent; border-bottom: 10px solid #ccc; }
        .legend-icon-trail { width: 6px; height: 6px; border-radius: 50%; background: #ccc; opacity: 0.8; }
    </style>
</head>
<body>
    <h1>🚀 Monitor galactique Live</h1>
    <div id="status">🔴 Initialisation du radar...</div>
    
    <div class="dashboard">
        <!-- Carte -->
        <div class="map-section">
            <div id="zoom-info">Zoom: 100% | Molette pour zoomer, Clic+Drag pour déplacer</div>
            <div class="map-viewport" id="viewport">
                <div class="map-container" id="grid"></div>
            </div>
        </div>
        
        <!-- Sidebar -->
        <div class="sidebar">
            <div class="leaderboard">
                <h2>🏆 classement Live</h2>
                <table>
                    <thead><tr><th>Équipe</th><th>Points</th><th>Crédits</th><th>🚀</th><th>🪐</th></tr></thead>
                    <tbody id="leaderboard-body">
                        <tr><td colspan="5" style="text-align:center;">Chargement...</td></tr>
                    </tbody>
                </table>
            </div>
            <div class="legend-box">
                <h3></h3>
                <div class="legend" id="legend"></div>
            </div>
            <div class="legend-box" id="info-panel" style="display:none; overflow-wrap: anywhere;">
                <h3>Secteur sélectionné</h3>
                <div id="info-content" style="font-size: 13px; color: #c5c6c7; line-height: 1.5;">Cliquez sur une case pour bloquer les infos.</div>
            </div>
        </div>
    </div>
    
    <div class="tooltip" id="tooltip"></div>
    
    <script>
        const grid = document.getElementById('grid');
        const viewport = document.getElementById('viewport');
        const tooltip = document.getElementById('tooltip');
        const legend = document.getElementById('legend');
        const leaderboardBody = document.getElementById('leaderboard-body');
        const zoomInfo = document.getElementById('zoom-info');
        
        // === ZOOM & PAN ===
        let scale = 1;
        let panX = 0, panY = 0;
        let isDragging = false;
        let startX, startY;
        
        function applyTransform() {
            grid.style.transform = `translate(${panX}px, ${panY}px) scale(${scale})`;
            zoomInfo.textContent = `Zoom: ${Math.round(scale * 100)}% | Molette pour zoomer, Clic+Drag pour déplacer`;
        }
        
        viewport.addEventListener('wheel', (e) => {
            e.preventDefault();
            const delta = e.deltaY > 0 ? -0.15 : 0.15;
            scale = Math.min(5, Math.max(1.0, scale + delta));
            applyTransform();
        }, { passive: false });
        
        viewport.addEventListener('mousedown', (e) => {
            isDragging = true;
            startX = e.clientX - panX;
            startY = e.clientY - panY;
            viewport.style.cursor = 'grabbing';
        });
        
        document.addEventListener('mousemove', (e) => {
            if (!isDragging) return;
            panX = e.clientX - startX;
            panY = e.clientY - startY;
            applyTransform();
        });
        
        document.addEventListener('mouseup', () => {
            isDragging = false;
            viewport.style.cursor = 'grab';
        });
        
        // === GRID INIT ===
        const cells = {};
        for (let y = 0; y < 58; y++) {
            for (let x = 0; x < 58; x++) {
                const cell = document.createElement('div');
                cell.className = 'cell';
                
                cell.onmouseover = (e) => {
                    if (isDragging) return;
                    tooltip.innerHTML = cell.dataset.tooltip || `<strong>Vide (${x}, ${y})</strong>`;
                    tooltip.style.display = 'block';
                    tooltip.style.left = Math.min(e.clientX + 15, window.innerWidth - 360) + 'px';
                    tooltip.style.top = Math.min(e.clientY + 15, window.innerHeight - 150) + 'px';
                };
                cell.onmouseout = () => { tooltip.style.display = 'none'; };
                cell.onclick = (e) => {
                    if (isDragging) return;
                    document.getElementById('info-panel').style.display = 'block';
                    document.getElementById('info-content').innerHTML = cell.dataset.tooltip || `<strong>Vide (${x}, ${y})</strong>`;
                    document.querySelectorAll('.cell.selected').forEach(c => c.classList.remove('selected'));
                    cell.classList.add('selected');
                };
                
                grid.appendChild(cell);
                cells[`${x}-${y}`] = cell;
            }
        }
        
        const shipTrails = {};
        const MAX_TRAIL_LENGTH = 12;
        let lastSelectedKey = null;

        // === DATA UPDATE ===
        async function updateMap() {
            try {
                const res = await fetch('/api/data');
                const data = await res.json();
                
                if(!data.leaderboard || data.leaderboard.length === 0) return;
                
                document.getElementById('status').innerText = "🟢 Connecté - MAJ : " + new Date().toLocaleTimeString();
                
                // Leaderboard
                leaderboardBody.innerHTML = '';
                data.leaderboard.forEach((team, idx) => {
                    const tr = document.createElement('tr');
                    const isUs = team.nom.includes('Sudo Win');
                    if (isUs) tr.className = 'us-row';
                    tr.innerHTML = `
                        <td><div class="team-name"><div class="team-color-dot" style="background:${team.couleur};"></div>${team.nom}</div></td>
                        <td style="font-weight:bold; color:white;">${team.points}</td>
                        <td style="color:#f5d033;">💰${team.credits}</td>
                        <td>🚀${team.vaisseaux}</td>
                        <td style="color:#a970ff;">🪐${team.planetes}</td>
                    `;
                    leaderboardBody.appendChild(tr);
                });

                // Legend
                legend.innerHTML = '';
                for (const [id, e] of Object.entries(data.couleurs)) {
                    legend.innerHTML += `<div class="legend-item"><div class="legend-icon" style="background:${e.couleur};"></div><span>${e.nom}</span></div>`;
                }
                legend.innerHTML += `<div class="legend-item"><div class="legend-icon" style="background:#555;"></div><span>Neutre</span></div>`;
                legend.innerHTML += `<div class="legend-item"><div class="legend-icon-asteroid"></div><span>Astéroïdes</span></div>`;
                legend.innerHTML += `<div class="legend-item"><div class="legend-icon-ship"></div><span>Vaisseau</span></div>`;
                legend.innerHTML += `<div class="legend-item"><div class="legend-icon-trail"></div><span>Traces</span></div>`;

                // Update trails
                const currentShipIds = new Set();
                for (const v of data.vaisseaux) {
                    const shipId = v.id || v.nom;
                    if (!shipId) continue;
                    currentShipIds.add(shipId);
                    if (!shipTrails[shipId]) shipTrails[shipId] = [];
                    const trail = shipTrails[shipId];
                    const lastPos = trail[trail.length - 1];
                    if (!lastPos || lastPos.x !== v.x || lastPos.y !== v.y) {
                        trail.push({x: v.x, y: v.y, color: v.couleur});
                        if (trail.length > MAX_TRAIL_LENGTH) trail.shift();
                    }
                }
                
                // Cleanup lost ships
                for (const shipId in shipTrails) {
                    if (!currentShipIds.has(shipId) && shipTrails[shipId].length > 0) {
                        // Slowly fade out lost ship trails by popping
                        shipTrails[shipId].shift();
                        if (shipTrails[shipId].length === 0) {
                            delete shipTrails[shipId];
                        }
                    }
                }

                // Build trail map
                const trailMap = {};
                for (const [shipId, trail] of Object.entries(shipTrails)) {
                    trail.forEach((pos, idx) => {
                        const k = `${pos.x}-${pos.y}`;
                        if (!trailMap[k]) trailMap[k] = [];
                        trailMap[k].push({ color: pos.color, opacity: ((idx + 1) / trail.length) * 0.7 });
                    });
                }

                // Vaisseaux map
                const vMap = {};
                for (const v of data.vaisseaux) {
                    const k = `${v.x}-${v.y}`;
                    if (!vMap[k]) vMap[k] = [];
                    vMap[k].push(v);
                }

                // Render
                for (let y = 0; y < 58; y++) {
                    for (let x = 0; x < 58; x++) {
                        const key = `${x}-${y}`;
                        const cell = cells[key];
                        cell.innerHTML = '';
                        let ttip = `<strong>Espace vide (${x}, ${y})</strong>`;
                        
                        const p = data.planetes[key];
                        if (p) {
                            const pDiv = document.createElement('div');
                            if (p.type === "CHAMPS_ASTEROIDES") {
                                pDiv.className = 'asteroid';
                                ttip = `<strong style="color:#e0e0a8">⛏️ ${p.nom} [ASTÉROÏDES]</strong><br>Position: (${x}, ${y})<br>Minerai dispo: <b style="color:#e0e0a8">${p.minerai}</b>`;
                            } else {
                                if (p.equipe === "Aucun (Neutre)") {
                                    pDiv.className = 'planet-neutral';
                                } else {
                                    pDiv.className = 'planet';
                                    pDiv.style.backgroundColor = p.couleur;
                                    pDiv.style.borderColor = p.couleur;
                                    pDiv.style.boxShadow = `0 0 6px ${p.couleur}`;
                                }
                                ttip = `<strong style="color:${p.couleur}">🪐 ${p.nom} [${p.type}]</strong><br>Équipe: <b style="color:${p.couleur}">${p.equipe}</b><br>Position: (${x}, ${y})<br>PV: ${p.pv} | Minerai: ${p.minerai}`;
                            }
                            cell.appendChild(pDiv);
                        }
                        
                        const tHere = trailMap[key];
                        if (tHere) {
                            tHere.forEach(t => {
                                const tDiv = document.createElement('div');
                                tDiv.className = 'trail-dot';
                                tDiv.style.backgroundColor = t.color;
                                tDiv.style.opacity = t.opacity;
                                cell.appendChild(tDiv);
                            });
                        }
                        
                        const vHere = vMap[key];
                        if (vHere && vHere.length > 0) {
                            const vLine = vHere.map(v => `<br>🚀 <b>${v.nom}</b> [<span style="cursor:pointer;background:#21262d;padding:2px 5px;border-radius:3px;border:1px solid #30363d;transition:0.2s;" onclick="navigator.clipboard.writeText('${v.id}'); this.innerText='✓ Copié!'; setTimeout(()=>this.innerText='ID: ${v.id}', 1000);" title="Cliquez pour copier">ID: ${v.id}</span>] (<span style="color:${v.couleur}">${v.equipe}</span>) | PV: ${v.pv} | Soute: ${v.minerai}`).join('');
                            if(p) ttip += `<hr style="border-color:#30363d"><b>Vaisseaux:</b>${vLine}`;
                            else ttip = `<strong>Position (${x}, ${y})</strong><hr style="border-color:#30363d"><b>Vaisseaux:</b>${vLine}`;
                            
                            const vDiv = document.createElement('div');
                            vDiv.className = 'ship';
                            vDiv.style.borderBottomColor = vHere[0].couleur;
                            cell.appendChild(vDiv);
                        }
                        
                        cell.dataset.tooltip = ttip;
                        
                        // Update panel if this cell is currently selected
                        if (cell.classList.contains('selected')) {
                            document.getElementById('info-content').innerHTML = ttip;
                        }
                    }
                }
            } catch (err) {
                console.error(err);
            }
        }
        
        setInterval(updateMap, 2000);
        updateMap();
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
    PORT = 9090
    print("📡 Démarrage du moteur de fond (Backend Map Engine avec Scores)...")
    threading.Thread(target=fetch_data_loop, daemon=True).start()
    
    print("⏳ Attente du premier scan de la galaxie (5-10 secondes)...")
    time.sleep(5) 
    
    print(f"🚀 Serveur LIVE démarré sur http://localhost:{PORT}")
    print("Ferme ce terminal avec Ctrl+C pour arrêter le radar en direct.")
    webbrowser.open(f"http://localhost:{PORT}")
    
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), MapHandler) as httpd:
        httpd.serve_forever()
