from classes import Hub, Connection
import pygame


class Visualizer():
    def __init__(self, hubs: list[Hub], connections: list[Connection],
                 history: list[str]):
        self.hubs = hubs
        self.connections = connections
        self.history = history
        self.margin = 100
        self.width = 1200
        self.height = 800
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()
        self.background = pygame.image.load("images/war_background.jpg")
        self.current_turn = 0
        self.scale: int = 0.0
        self.center: tuple[int, int] = (0, 0)
        self.font_size = 42
        self.labels: dict[str, pygame.Surface] = {}

    # Disegna ad ogni turno lo stato dei droni
    def draw_stuff(self) -> None:
        # Carica la foto nello screen partendo dal punto in alto a sinistra
        self.background = pygame.transform.scale(self.background,
                                                 (self.width, self.height))
        self.screen.blit(self.background, (0, 0))
        self.get_scale_and_center()
        # Vengono rappresentate le connesioni
        for conn in self.connections:
            # Schermo, colore, punto di partenza, punto di arrivo, spessore
            pygame.draw.line(self.screen, (200, 200, 200),
                             self.on_the_screen(conn.hub0),
                             self.on_the_screen(conn.hub1), 3)
        # Viene definito il raggio degli hub
        radius = max(6, int(self.scale * 0.15))
        stuff_to_draw = self.history[self.current_turn]
        for hub in self.hubs:
            x_y = self.on_the_screen(hub)
            self.color = self.get_color(hub)
            # Schermo, colore, posizione, raggio, spessore
            pygame.draw.circle(self.screen, self.color, (x_y), radius)
            # Disegna il bordo degli hub
            pygame.draw.circle(self.screen, (0, 0, 0), x_y, radius, 2)

    def get_scale_and_center(self) -> None:
        min_x = self.hubs[0].x
        max_x = min_x
        min_y = self.hubs[0].y
        max_y = min_y
        # Si trova i valori piu' in alto, basso, destra e sinistra
        for hub in self.hubs:
            if min_x > hub.x:
                min_x = hub.x
            if max_x < hub.x:
                max_x = hub.x
            if min_y > hub.y:
                min_y = hub.y
            if max_y < hub.y:
                max_y = hub.y
        map_w = max_x - min_x
        map_h = max_y - min_y
        available_w = self.width - 2 * self.margin
        available_h = self.height - 2 * self.margin
        if map_w > 0:
            scale0 = available_w / map_w
        else:
            scale0 = float("inf")
        if map_h > 0:
            scale1 = available_h / map_h
        else:
            scale1 = float("inf")
        # Viene scelta la scala minore per rendere il tutto uniforme
        self.scale = min(scale0, scale1)
        if self.scale == float("inf"):
            self.scale = 1
        self.scale = min(self.scale, 150)
        self.center = ((max_x + min_x) / 2,
                       (max_y + min_y) / 2)

    def on_the_screen(self, hub: Hub) -> tuple[int, int]:
        x = self.width / 2 + (hub.x - self.center[0]) * self.scale
        y = self.height / 2 + (hub.y - self.center[1]) * self.scale
        return (x, y)

    def get_color(self, hub: Hub) -> pygame.Color:
        try:
            return pygame.Color(hub.color)
        except ValueError:
            return pygame.Color("Gray")
