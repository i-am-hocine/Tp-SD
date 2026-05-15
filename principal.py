import time
import threading
from processus import ProcessusRicartAgrawala

NB_PROCESSUS = 3
PORT_BASE = 5000
TOUS_PORTS = {i: PORT_BASE + i for i in range(NB_PROCESSUS)}

def executer_processus(pid):
    processus = ProcessusRicartAgrawala(pid, NB_PROCESSUS, TOUS_PORTS[pid], TOUS_PORTS)
    processus.demarrer_serveur()
    print(f"Process {pid} démarré sur le port {TOUS_PORTS[pid]}")
    
    iteration = 0
    while True:
        attente = 5 + (pid * 2)
        time.sleep(attente)
        iteration += 1
        print(f"Process {pid} : demande section critique (itération {iteration})")
        processus.demander_section_critique(temps_attente=1)
        print(f"Process {pid} : section critique libérée\n")

def main():
    print(f"Démarrage de {NB_PROCESSUS} processus pour l'algorithme de Ricart & Agrawala\n")
    
    for pid in range(NB_PROCESSUS):
        t = threading.Thread(target=executer_processus, args=(pid,), daemon=True)
        t.start()
        time.sleep(0.5)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nArrêt...")

if __name__ == "__main__":
    main()
