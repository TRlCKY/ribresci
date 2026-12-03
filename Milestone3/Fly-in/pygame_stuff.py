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
        self.scale: float = 0.0
        self.center: tuple[int, int] = (0, 0)
        self.font_size = 42
        self.labels: dict[str, pygame.Surface] = {}
        # Scala lo sfondo in base alle dimensioni della finestra
        self.background = pygame.transform.scale(self.background,
                                                 (self.width, self.height))
        # Aggiorna direttamente qui la scala e il centro, essendo sempre quelli
        self.get_scale_and_center()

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

    # Disegna ad ogni turno lo stato dei droni
    def draw_stuff(self) -> None:
        # Carica la foto nello screen partendo dal punto in alto a sinistra
        self.screen.blit(self.background, (0, 0))
        # Vengono rappresentate le connesioni
        for conn in self.connections:
            # Schermo, colore, punto di partenza, punto di arrivo, spessore
            pygame.draw.line(self.screen, (200, 200, 200),
                             self.on_the_screen(conn.hub0),
                             self.on_the_screen(conn.hub1), 3)
        # Viene definito il raggio degli hub
        radius = max(6, int(self.scale * 0.15))
        for hub in self.hubs:
            x_y = self.on_the_screen(hub)
            color = self.get_color(hub)
            # Schermo, colore, posizione, raggio, spessore
            pygame.draw.circle(self.screen, color, (x_y), radius)
            # Disegna il bordo degli hub
            pygame.draw.circle(self.screen, (0, 0, 0), x_y, radius, 2)
            # Scrive il nome dei droni partendo da 0 una sola volta, poi viene
            # salvato per i turni successivi
            if hub.name not in self.labels:
                self.labels[hub.name] = self.make_label(hub, color, radius)
            label = self.labels[hub.name]
            self.screen.blit(label, label.get_rect(center=x_y))
        # Ora si rappresentano i droni nei vari turni
        stuff_to_draw = self.history[self.current_turn]

    def on_the_screen(self, hub: Hub) -> tuple[int, int]:
        x = self.width / 2 + (hub.x - self.center[0]) * self.scale
        y = self.height / 2 + (hub.y - self.center[1]) * self.scale
        return (int(x), int(y))

    def get_color(self, hub: Hub) -> pygame.Color:
        try:
            return pygame.Color(hub.color)
        except ValueError:
            return pygame.Color("Gray")

    def make_label(self, hub: Hub, color: pygame.Color,
                   radius: int) -> pygame.Surface:
        brightness = 0.299 * color.r + 0.587 * color.g + 0.114 * color.b
        text_color = (0, 0, 0) if brightness > 150 else (255, 255, 255)
        # Larghezza massima: diametro meno un po' di respiro dal bordo
        max_width = radius * 2 - 8
        size = self.font_size
        while True:
            font = pygame.font.SysFont(None, size)
            label = font.render(hub.name, True, text_color)
            # Va bene se entra, oppure se siamo alla dimensione minima
            if label.get_width() <= max_width or size <= 8:
                return label
            size -= 1
