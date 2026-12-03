import sys
from parser import parser, get_values
# from classes import Drone, Hub, Connection, ParsingException
from solver import start
from classes import init_hubs, init_drones, init_connections, get_connected
# from classes import print_info
from pygame_stuff import Visualizer
import pygame


# E' il main
def main() -> None:
    # try:
    pygame.init()
    # font_dimension = 42
    argv = sys.argv
    running = True
    if len(argv) != 2:
        raise Exception("Number of arguments isn't 2. Wronge.")
    init_list = get_values(argv)
    parser(init_list, argv[1])
    # sizes: tuple[int, int, int, int] = get_sizes(init_list)
    # font = pygame.font.SysFont("papyrus", font_dimension)
    # Vengono inizializzati gli hub, i droni e le connessioni
    hubs = init_hubs(init_list)
    drones = init_drones(init_list)
    connections = init_connections(init_list, hubs)
    get_connected(connections, hubs)
    # layout = create_layout(screen, sizes, hubs)
    # Inizia la simulazione
    history = start(drones, connections, hubs)
    # print(history)
    current_turn = 0
    last_turn = len(history) - 1
    visualizer = Visualizer(hubs, connections, history)
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_RIGHT:
                    current_turn = min(current_turn + 1, last_turn)
                elif event.type == pygame.K_LEFT:
                    current_turn = max(current_turn - 1, 0)
        visualizer.draw_stuff(current_turn)
        pygame.display.flip()
        visualizer.clock.tick(30)
    pygame.quit()
    # except ParsingException as e:
    #     print(f"Got parsing Exception: {e}")
    # except Exception as e:
    #     print(f"Got Exception: {e}")


if __name__ == "__main__":
    main()
