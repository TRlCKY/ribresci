import sys
from parser import parser, get_values
from classes import Drone, Hub, Connection  # ParsingException
from classes import init_hubs, init_drones, init_connections, get_connected
# from classes import print_info
from solver import dijkstra, get_near_conn_hub
from utils import check_drones, has_room, update_connection
import pygame


# E' il main
def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    clock = pygame.time.Clock()
    screen_w_h = screen.get_size()
    font_dimension = 42
    running = True
    argv = sys.argv
    # try:
    if len(argv) != 2:
        raise Exception("Number of arguments isn't 2. Wronge.")
    init_list = get_values(argv)
    parser(init_list, argv[1])
    w_h: tuple[int, int, int, int] = get_sizes(init_list)
    font = pygame.font.SysFont("papyrus", font_dimension)
    # Vengono inizializzati gli hub, i droni e le connessioni
    hubs = init_hubs(init_list)
    drones = init_drones(init_list)
    connections = init_connections(init_list, hubs)
    get_connected(connections, hubs)
    # Inizia la simulazione
    start(drones, connections, hubs)
    while running:
        running = False
    # except ParsingException as e:
    #     print(f"Got parsing Exception: {e}")
    # except Exception as e:
    #     print(f"Got Exception: {e}")
    pygame.quit()


def get_sizes(init_list: list[str]) -> tuple[int, int, int, int]:
    max_w = 0
    min_w = 0
    max_h = 0
    min_h = 0

    # Prende i primi valori disponibili come valori iniziali
    for string in init_list:
        if (string.startswith('start_hub') or string.startswith('hub')
           or string.startswith('end_hub')):
            str0 = string.split(' ')
            max_w = int(str0[2])
            max_h = int(str0[3])
            min_w = max_w
            min_h = max_h
            break

    # Vengono trovati i valori massimi e minimi per rappresentare gli hub
    # proporzionalmente
    for str in init_list:
        if (str.startswith('start_hub') or str.startswith('hub')
           or str.startswith('end_hub')):
            str00 = str.split(' ')
            poss_x = int(str00[2])
            poss_y = int(str00[3])
            if poss_x > max_w:
                max_w = poss_x
            if poss_x < min_w:
                min_w = poss_x
            if poss_y > max_h:
                max_h = poss_y
            if poss_y < min_h:
                min_h = poss_y
    return (max_w, min_w, max_h, min_h)


# Inizia la simulazione
def start(d_list: list[Drone], c_list: list[Connection],
          h_list: list[Hub]) -> None:
    distances: dict[str, int] = dijkstra(h_list)
    start_hub: Hub | None = None
    # Trova l'hub di partenza
    for h in h_list:
        if h.type == "start":
            start_hub = h
            break
    if start_hub is None:
        raise Exception("There's something wrong, I can feel it. No start hub "
                        "in hub list.")
    current_turn = 1
    # I droni partono da start e hanno visitato solo quello
    for drone in d_list:
        drone.current_hub = start_hub
        drone.visited.append(start_hub)
    # Continua ad andare fino a quando non arrivano tutti i droni alla fine
    while True:
        if check_drones(d_list) is True:
            break
        print(f"\nTurn {current_turn}:")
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
                for conn in drone.current_hub.connected:
                    hub1 = get_near_conn_hub(drone.current_hub, conn)
                    # Vengono considerati solo quelli non visitati
                    if hub1 not in drone.visited:
                        poss_hubs.append(hub1)
                best_dist = int(distances.get(drone.current_hub.name))
                best_hub: Hub | None = None
                # Vengono aggiornati gli hub visitati
                if drone.current_hub not in drone.visited:
                    drone.visited.append(drone.current_hub)
                for poss in poss_hubs:
                    # Controlla se l'hub e la connessone sono liberi e viene
                    # scelto quello con costo minore e in caso di parita' si
                    # controlla se uno dei vari hub ha una priority
                    if has_room(drone.current_hub, poss, c_list):
                        if ((best_dist > distances.get(poss.name))
                            or (best_dist == distances.get(poss.name)
                                and poss.zone == "priority")):
                            best_dist = distances.get(poss.name)
                            # Alla fine del for il drone di turno sara' nel
                            # percorso disponibile piu' veloce, oppure aspetta
                            best_hub = poss
                if best_hub is not None:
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
                drone.current_hub.current_drones += 1
                if drone.prev_connection is not None:
                    drone.prev_connection.drones_inside -= 1
                drone.current_connection.drones_inside += 1
                drone.next_hub = None
            elif best_hub.zone == "restricted":
                # Si aggiornano i valori dell'hub che viene lasciato
                drone.prev_hub = drone.current_hub
                drone.current_hub = None
                drone.next_hub = best_hub
                drone.current_connection.drones_inside += 1
                drone.status = "restricted"
            elif best_hub.zone == "normal" or best_hub.zone == "priority":
                drone.status = "reach"
                # Si aggiornano i valori delle connessioni e degli hub
                drone.prev_hub = drone.current_hub
                drone.current_hub = best_hub
                if drone.prev_hub is not None:
                    drone.prev_hub.current_drones -= 1
                drone.current_hub.current_drones += 1
                if drone.prev_connection is not None:
                    drone.prev_connection.drones_inside -= 1
                drone.current_connection.drones_inside += 1
            # Il drone compie un azione e stampa il suo status
            drone.print_status(drone.current_hub)
            if (drone.current_hub is not None
               and drone.current_hub.type == 'end'):
                drone.status = "finish"
                drone.current_connection.drones_inside -= 1
        current_turn += 1


if __name__ == "__main__":
    main()
