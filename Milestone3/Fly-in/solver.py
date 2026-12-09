from classes import Hub, Connection, Drone
from utils import check_drones, take_image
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
        # Le connessioni contano solo i droni che le usano in questo turno
        for conn in c_list:
            conn.drones_inside = 0
        acted: set[int] = set()
        # 1) Droni in volo verso una zona restricted: arrivano ora
        for drone in d_list:
            if drone.status == "restricted" and drone.next_hub is not None:
                arrived = drone.next_hub
                drone.current_hub = arrived
                drone.next_hub = None
                drone.status = "reach"
                string += drone.print_status(arrived)
                if arrived.type == "end":
                    drone.status = "finish"
                acted.add(drone.id)
        # 2) Tutti gli altri droni
        for drone in d_list:
            cur = drone.current_hub
            if drone.id in acted or cur is None or cur.type == "end":
                continue
            best_hub: Hub | None = None
            best_conn: Connection | None = None
            best_dist = distances[cur.name]
            for conn in cur.connected:
                poss = get_near_conn_hub(cur, conn)
                if poss.name in drone.visited or poss.zone == "blocked":
                    continue
                if (conn.drones_inside >= conn.max_link_capacity
                   or poss.current_drones >= poss.max_drones):
                    continue
                dist = distances[poss.name]
                if (dist < best_dist
                   or (dist == best_dist and poss.zone == "priority")):
                    best_dist = dist
                    best_hub = poss
                    best_conn = conn
            if best_hub is None or best_conn is None:
                drone.status = "wait"
                string += drone.print_status(cur)
                continue
            # Il drone lascia cur e occupa subito best_hub (anche se
            # restricted, cosi' al turno dopo e' sicuro che trovi posto)
            cur.current_drones -= 1
            best_hub.current_drones += 1
            best_conn.drones_inside += 1
            drone.visited.append(best_hub.name)
            drone.prev_hub = cur
            if best_hub.zone == "restricted":
                drone.current_hub = None
                drone.next_hub = best_hub
                drone.status = "restricted"
            else:
                drone.current_hub = best_hub
                drone.status = "reach"
            string += drone.print_status(best_hub)
            if best_hub.type == "end":
                drone.status = "finish"
        if current_turn > 420:
            raise Exception("Bruh.")
        history.append(string)
        images.append(take_image(d_list))
        current_turn += 1
    return history, images
