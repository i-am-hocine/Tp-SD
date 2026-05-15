import socket
import threading
import time

class ProcessusRicartAgrawala:
    def __init__(self, pid, total_processus, port, tous_ports):
        self.pid = pid
        self.total_processus = total_processus
        self.port = port
        self.tous_ports = tous_ports
        self.clock = 0
        self.etat = "LIBERE"
        self.file_deferred = []
        self.reponses = {}
        self.server_socket = None
        self.lock = threading.Lock()
        
    def incrementer_clock(self):
        with self.lock:
            self.clock += 1
            return self.clock
    
    def maj_clock(self, clock_recu):
        with self.lock:
            self.clock = max(self.clock, clock_recu) + 1
    
    def demarrer_serveur(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('localhost', self.port))
        self.server_socket.listen(self.total_processus)
        self.server_socket.settimeout(1.0)
        threading.Thread(target=self._accepter_connexions, daemon=True).start()
    
    def _accepter_connexions(self):
        while True:
            try:
                conn, _ = self.server_socket.accept()
                conn.settimeout(2.0)
                threading.Thread(target=self._traiter_connexion, args=(conn,), daemon=True).start()
            except socket.timeout:
                pass
            except Exception:
                pass
    
    def _traiter_connexion(self, conn):
        try:
            data = conn.recv(1024).decode()
            if data:
                parties = data.split(':')
                type_msg = parties[0]
                
                if type_msg == "REQUEST":
                    pid_emetteur = int(parties[1])
                    clock_emetteur = int(parties[2])
                    self.traiter_demande(pid_emetteur, clock_emetteur)
                elif type_msg == "REPLY":
                    pid_emetteur = int(parties[1])
                    self.traiter_reponse(pid_emetteur)
        except socket.timeout:
            pass
        except Exception as e:
            pass
        finally:
            conn.close()
    
    def envoyer_demande(self):
        self.etat = "VOULU"
        self.clock = self.incrementer_clock()
        self.reponses.clear()
        
        msg_demande = f"REQUEST:{self.pid}:{self.clock}"
        
        for autre_pid in range(self.total_processus):
            if autre_pid != self.pid:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2.0)
                try:
                    sock.connect(('localhost', self.tous_ports[autre_pid]))
                    sock.send(msg_demande.encode())
                    print(f"Process {self.pid} : REQUEST envoyé")
                except Exception:
                    pass
                finally:
                    sock.close()
    
    def traiter_demande(self, pid_emetteur, clock_emetteur):
        self.maj_clock(clock_emetteur)
        
        if self.etat == "LIBERE" or (self.etat == "VOULU" and (clock_emetteur, pid_emetteur) < (self.clock, self.pid)):
            self.envoyer_reponse(pid_emetteur)
        else:
            self.file_deferred.append(pid_emetteur)
    
    def envoyer_reponse(self, pid_cible):
        msg_reponse = f"REPLY:{self.pid}"
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2.0)
        try:
            sock.connect(('localhost', self.tous_ports[pid_cible]))
            sock.send(msg_reponse.encode())
            print(f"Process {self.pid} : REPLY envoyé à {pid_cible}")
        except Exception:
            pass
        finally:
            sock.close()
    
    def traiter_reponse(self, pid_emetteur):
        self.reponses[pid_emetteur] = True
    
    def attendre_entree_sc(self):
        while len(self.reponses) < self.total_processus - 1:
            time.sleep(0.01)
    
    def entrer_section_critique(self):
        print(f"Process {self.pid} : entrée en section critique")
        self.etat = "TENU"
    
    def quitter_section_critique(self):
        print(f"Process {self.pid} : sortie de section critique")
        self.etat = "LIBERE"
        
        deferred = self.file_deferred.copy()
        self.file_deferred.clear()
        
        for pid_deferred in deferred:
            self.envoyer_reponse(pid_deferred)
    
    def demander_section_critique(self, temps_attente=2):
        self.envoyer_demande()
        self.attendre_entree_sc()
        self.entrer_section_critique()
        time.sleep(temps_attente)
        self.quitter_section_critique()
