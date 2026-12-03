from classes import Hub, Connection
import pygame


class Visualizer():
    def __init__(self, hubs: list[Hub], connections: list[Connection],
                 history: list[str]):
        self.hubs = hubs
        self.connections = connections
        self.history = history
        self.screen = pygame.display.set_mode((800, 600))
        self.clock = pygame.time.Clock()
        # self.background = pygame.image.load("images/war_background.jpg")
        self.font = 0
        self.small_font = 0
        self.label_cache = 0
        self.current_turn = 0

    # Disegna ad ogni turno lo stato dei droni
    def draw_stuff(self) -> None:
        # Carica la foto nello screen partendo dal punto in alto a sinistra
        # self.screen.blit(self.background, (0, 0))
        stuff_to_draw = self.history[self.current_turn]
        for hub in self.hubs:
            pygame.draw.circle(self.screen, hub.color, (hub.x * 50 + 400, - (hub.y * 50) + 300), 10)

    def get_external_values(self) -> tuple[int, int, int, int]:
        min_x = self.hubs[0].x
        max_x = min_x
        min_y = self.hubs[0].y
        max_y = min_y
        for hub in self.hubs:
            if min_x > hub.x:
                min_x = hub.x
            if max_x < hub.x:
                max_x = hub.x
            if min_y > hub.y:
                min_y = hub.y
            if max_y < hub.y:
                max_y = hub.y
        return [max_x, min_x, max_y, min_y]
