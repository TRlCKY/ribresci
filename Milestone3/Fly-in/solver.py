from classes import Hub, Connection, Drone
from utils import check_drones, has_room, update_connection, take_image
import heapq


# Prende l'hub vicino (mind blowing)
def get_near_conn_hub(hub: Hub, connection: Connection) -> Hub:
    if connection.hub0.name == hub.name:
        return connection.hub1
    else:
        return connection.hub0


# Restituisce un dict con i costi da ogni hub fino a end
def dijkstra(hub_list: list[Hub]) -> dict[str, int]:
    distances: dict[str, int] = {}
    end_hub: Hub | None = None
    for h in hub_list:
        # Imposta a ogni hub come distanza la piu' alta (sys.maxint) (si pensa)
        distances[h.name] = 1000000000
        if h.type == "end":
            end_hub = h
    if end_hub is None:
        return distances
    # La distanza da start e' 0
    distances[end_hub.name] = 0
    # Distanza, Nome, Hub
    heap: list[tuple[int, str, Hub]] = []
    # Nell'heap viene inserito start che stara' sempre in cima essendo quello
    # con il valore piu' piccolo(sono ordinati in ordine crescente)
    heapq.heappush(heap, (0, end_hub.name, end_hub))
    while heap:
        el = heapq.heappop(heap)
        dist = el[0]
        hub = el[2]
        if dist > distances[hub.name]:
            continue
        for conn in hub.connected:
            nxt = get_near_conn_hub(hub, conn)
            if nxt.zone == 'blocked':
                continue
            new_cost = dist + hub.cost
            if new_cost < distances[nxt.name]:
                distances[nxt.name] = new_cost
                heapq.heappush(heap, (new_cost, nxt.name, nxt))
    return distances


# Inizia la simulazione
def start(d_list: list[Drone], c_list: list[Connection],
          h_list: list[Hub]) -> tuple[list[str],
                                      list[list[tuple[float, float]]]]:
    current_turn = 0
    distances: dict[str, int] = dijkstra(h_list)
    start_hub: Hub | None = None
    history: list[str] = []
    images: list[list[tuple[float, float]]] = []
    # Trova l'hub di partenza
    for h in h_list:
        if h.type == "start":
            start_hub = h
            break
    if start_hub is None:
        raise Exception("There's something wrong, I can feel it. No start hub "
                        "in hub list.")
    # I droni partono da start e hanno visitato solo quello
    for drone in d_list:
        drone.current_hub = start_hub
        drone.visited.append(start_hub.name)
    # Viene presa la fase iniziale da rappresentare
    images.append(take_image(d_list))
    # Continua ad andare fino a quando non arrivano tutti i droni alla fine
    while True:
        string = ""
        if current_turn == 0:
            current_turn += 1
            for drone in d_list:
                if drone.current_hub is not None:
                    string += drone.print_status(drone.current_hub)
            history.append(string)
            string = ""
        if check_drones(d_list) is True:
            break
        string += f"Turn {current_turn}:\n"
        # Inizio turno
        for drone in d_list:
            poss_hubs: list[Hub] = []
            # I droni che sono su end non fanno nulla
            if (drone.current_hub is not None
               and drone.current_hub.type == "end"):
                drone.status = "finish"
                continue
            if drone.status == "restricted":
                drone.status = "reach"
            else:
                # Si trovano gli hub raggiungibili
                if drone.current_hub is not None:
                    for conn in drone.current_hub.connected:
                        hub1 = get_near_conn_hub(drone.current_hub, conn)
                        # Vengono considerati solo quelli non visitati
                        if hub1.name not in drone.visited:
                            poss_hubs.append(hub1)
                    best_dist = distances.get(drone.current_hub.name)
                else:
                    best_dist = None
                best_hub: Hub | None = None
                # Vengono aggiornati gli hub visitati
                if (drone.current_hub is not None and
                   drone.current_hub.name not in drone.visited):
                    drone.visited.append(drone.current_hub.name)
                for poss in poss_hubs:
                    # Controlla se l'hub e la connessone sono liberi e viene
                    # scelto quello con costo minore e in caso di parita' si
                    # controlla se uno dei vari hub ha una priority
                    if (drone.current_hub is not None and
                       has_room(drone.current_hub, poss, c_list)):
                        dist = distances.get(poss.name)
                        if (best_dist is not None and
                            dist is not None and
                            ((best_dist > dist)
                             or (best_dist == dist
                                 and poss.zone == "priority"))):
                            best_dist = dist
                            # Alla fine del for il drone di turno sara' nel
                            # percorso disponibile piu' veloce, oppure aspetta
                            best_hub = poss
                if best_hub is not None and drone.current_hub is not None:
                    update_connection(drone, drone.current_hub,
                                      best_hub, c_list)
            # Vengono aggiornate le posizioni dei droni i loro status
            # Se best_hub resta None, non ci sono movimenti disponibili
            if best_hub is None:
                drone.status = "wait"
            # Quando current_hub = None significa che arriva all'hub restricted
            elif drone.current_hub is None:
                drone.status = "reach"
                drone.current_hub = drone.next_hub
                # Si aggiornano i valori delle connessioni e degli hub
                if drone.prev_hub is not None:
                    drone.prev_hub.current_drones -= 1
                if drone.current_hub is not None:
                    drone.current_hub.current_drones += 1
                if drone.prev_connection is not None:
                    drone.prev_connection.drones_inside -= 1
                if drone.current_connection is not None:
                    drone.current_connection.drones_inside += 1
                drone.next_hub = None
            elif best_hub.zone == "restricted":
                # Si aggiornano i valori dell'hub che viene lasciato
                drone.prev_hub = drone.current_hub
                drone.current_hub = None
                drone.next_hub = best_hub
                if drone.current_connection is not None:
                    drone.current_connection.drones_inside += 1
                drone.status = "restricted"
            elif best_hub.zone == "normal" or best_hub.zone == "priority":
                drone.status = "reach"
                # Si aggiornano i valori delle connessioni e degli hub
                drone.prev_hub = drone.current_hub
                drone.current_hub = best_hub
                if drone.prev_hub is not None:
                    drone.prev_hub.current_drones -= 1
                if drone.current_hub is not None:
                    drone.current_hub.current_drones += 1
                if drone.prev_connection is not None:
                    drone.prev_connection.drones_inside -= 1
                if drone.current_connection is not None:
                    drone.current_connection.drones_inside += 1
            # Il drone compie un azione e stampa il suo status
            hub_curr = drone.current_hub
            if hub_curr is not None:
                string += drone.print_status(hub_curr)
            if (drone.current_hub is not None
               and drone.current_hub.type == 'end'):
                drone.status = "finish"
                if drone.current_connection is not None:
                    drone.current_connection.drones_inside -= 1
        history.append(string)
        images.append(take_image(d_list))
        current_turn += 1
    return history, images
