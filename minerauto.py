import api
import navigation

token = api.get_token()

if not token:
    print("❌ Erreur d'authentification.")
    exit()


# Ta Base pour déposer
BASE_X = 17
BASE_Y = 2

class minage:
    def __init__(self,x,y, uid):
        self.MINE_X = x
        self.MINE_Y = y
        self.id = uid
        self.plein = True

    def update(self):
        vaisseau = api.get_vaisseau(token, self.id)
        self.plein = vaisseau.get('mineraiTransporte', 0) != 0
        cible_x = self.MINE_X if self.plein else BASE_X
        cible_y = self.MINE_Y if self.plein else BASE_Y
        v_x, v_y = vaisseau['positionX'], vaisseau['positionY']


        if navigation.est_adjacent(v_x, v_y, cible_x, cible_y):
            if self.plein:
                self.recolte(cible_x,cible_y)
            else:
                self.pose(cible_x,cible_y)
        else:
           self.bouge(x,y,v_x,v_y)

    def bouge(self, x, y, v_x, v_y):
        meilleurs_voisins = navigation.obtenir_voisins_possibles(v_x, v_y, x, y)
        for next_x, next_y in meilleurs_voisins:
            print(f"Déplacement vers X={next_x}, Y={next_y}...")
            api.envoyer_ordre(token, self.id, "DEPLACEMENT", next_x, next_y)
            if succes or "indisponible" in str(reponse).lower():
                time.sleep(10)
                return succes, reponse
        
        

    def recolte(self, x, y):
        print("⛏️ En orbite de la mine. Récolte en cours...")
        succes, reponse = api.envoyer_ordre(token, self.id, "RECOLTER", x, y)
        time.sleep(24)
        return succes, reponse


    def pose(self, x, y):
        print("💰 En orbite de la base. Dépôt des ressources...")
        succes, reponse = api.envoyer_ordre(token, self.id, "DEPOSER", x, y)
        time.sleep(24)
        return succes, reponse


import threading

class GestionnaireMinage:
    def __init__(self):
        self.minages = {}
        self.threads = {}
        self.lock = threading.Lock()
    
    def ajouter_minage(self, x, y, uid):
        """Crée un minage et lance un thread pour le gérer"""
        with self.lock:
            if uid not in self.minages:
                m = minage(x, y, uid)
                self.minages[uid] = m
                
                # Lance le thread pour ce minage
                thread = threading.Thread(
                    target=self._boucle_minage,
                    args=(uid,),
                    daemon=False
                )
                self.threads[uid] = thread
                thread.start()
                print(f"✅ Minage {uid} lancé")
    
    def _boucle_minage(self, uid):
        """Boucle infinie pour un minage (s'exécute dans son propre thread)"""
        while uid in self.minages:
            try:
                minage_obj = self.minages[uid]
                minage_obj.update()
            except Exception as e:
                print(f"❌ Erreur minage {uid}: {e}")
            
            # Sleep court pour pas surcharger - chaque thread dort indépendamment
            time.sleep(1)
    
    def arreter_minage(self, uid):
        """Arrête un minage spécifique"""
        with self.lock:
            if uid in self.minages:
                del self.minages[uid]
                print(f"⛔ Minage {uid} arrêté")
    
    def arreter_tous(self):
        """Arrête tous les minages"""
        with self.lock:
            uids = list(self.minages.keys())
        
        for uid in uids:
            self.arreter_minage(uid)
        
        # Attend que tous les threads se terminent
        for thread in self.threads.values():
            thread.join(timeout=5)
        
        print("🛑 Tous les minages arrêtés")
    
    def get_status(self):
        """Retourne le statut de tous les minages"""
        with self.lock:
            return {uid: m.plein for uid, m in self.minages.items()}


gestionnaire = GestionnaireMinage()
gestionnaire._boucle_minage()