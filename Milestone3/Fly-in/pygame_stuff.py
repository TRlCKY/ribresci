from classes import Hub, Connection
import pygame


class Visualizer():
    def __init__(self, hubs: list[Hub], connections: list[Connection],
                 history: list[str]):
        self.hubs = hubs
        self.connections = connections
        self.history = history
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.clock = pygame.time.Clock()
        self.background = pygame.image.load("images/war_background.jpg")
        self.font = 0
        self.small_font = 0
        self.label_cache = 0

    # Disegna ad ogni turno lo stato dei droni
    def draw_stuff(self, turn: int) -> None:
        # Carica la foto nello screen partendo dal punto in alto a sinistra
        self.screen.blit(self.background, (0, 0))
        stuff_to_draw = self.history[turn]
