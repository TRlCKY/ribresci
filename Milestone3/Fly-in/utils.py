from classes import Hub, Connection, Drone


# Dopo che un drone cambia hub viene aggiornata la connessione nuova e quella
# precedente e' salvata in un altro variabile
def update_connection(drone: Drone, curr_hub: Hub, poss: Hub,
                      connections: list[Connection]) -> None:
    for conn in connections:
        if ((curr_hub == conn.hub0 and poss == conn.hub1) or
           (curr_hub == conn.hub1 and poss == conn.hub0)):
            drone.prev_connection = drone.current_connection
            drone.current_connection = conn


# Controlla che l'hub passato come paramentro sia accessibile o meno
def has_room(curr_hub: Hub, poss_hub: Hub,
             connectins: list[Connection]) -> bool:
    for conn in connectins:
        if ((curr_hub == conn.hub0 and poss_hub == conn.hub1) or
           (curr_hub == conn.hub1 and poss_hub == conn.hub0)):
            if (conn.drones_inside < conn.max_link_capacity
               and poss_hub.current_drones < poss_hub.max_drones):
                return True
    return False


# Controlla se tutti i droni sono arrivati nell'end_hub
def check_drones(d_list: list[Drone]) -> bool:
    x = 0
    for d in d_list:
        if d.current_hub is not None and d.current_hub.type == "end":
            x += 1
    if x == len(d_list):
        return True
    return False


# Restituisce una lista con le coordinate dei vari droni
def take_image(d_list: list[Drone]) -> list[tuple[float, float]]:
    img: list[list[tuple[float, float]]] = []
    for drone in d_list:
        if drone.current_hub is not None:
            # Caso in cui il drone non e' in una zona restricted
            img.append((float(drone.current_hub.x),
                        float(drone.current_hub.y)))
        elif drone.prev_hub is not None and drone.next_hub is not None:
            # Caso in cui il drone si trova a meta' della connessione
            img.append(((drone.prev_hub.x + drone.next_hub.x) / 2,
                       (drone.prev_hub.y + drone.next_hub.y) / 2))
        else:
            img.append((0.0, 0.0))
    return img
