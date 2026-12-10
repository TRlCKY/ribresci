from classes import Hub, Connection
import pygame


class Visualizer():
    def __init__(self, hubs: list[Hub], connections: list[Connection],
                 history: list[str], images: list[list[tuple[float, float]]]):
        self.hubs = hubs
        self.connections = connections
        self.margin = 150
        self.width = 1600
        self.height = 1000
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()
        # self.background = pygame.image.load("images/Background.png")
        self.background = pygame.image.load("images/War_background.jpg")
        self.previous_turn = 0
        self.current_turn = 0
        self.scale: float = 0.0
        self.history = history
        self.images = images
        self.center: tuple[float, float] = (0, 0)
        self.font_size = 42
        self.hub_font = pygame.font.SysFont("papyrus", 22)
        self.turn_font = pygame.font.SysFont("papyrus", 36)
        self.labels: dict[str, pygame.surface.Surface] = {}
        self.animation = 1.0
        self.speed = 0.05
        # Scala lo sfondo in base alle dimensioni della finestra
        self.background = pygame.transform.scale(self.background,
                                                 (self.width, self.height))
        # Aggiorna direttamente qui la scala e il centro, essendo sempre quelli
        self.get_scale_and_center()
        self.radius = max(15, int(self.scale * 0.25))
        self.drone_size = int(self.radius * 1.2)
        # self.drone_img = self.load_drone_img("Drone.png")
        # self.cooler_img = self.load_drone_img("Drone_finish.png")
        self.drone_img = self.load_drone_img("Daniel.png")
        self.cooler_img = self.load_drone_img("Cooler_Daniel.png")
        self.hub_img = self.load_hub_img()
        self.end_pos: tuple[float, float] = (0.0, 0.0)
        for hub in self.hubs:
            if hub.type == "end":
                self.end_pos = (float(hub.x), float(hub.y))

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
        self.scale = min(self.scale, 250)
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
                             self.on_the_screen(conn.hub0.x, conn.hub0.y),
                             self.on_the_screen(conn.hub1.x, conn.hub1.y), 3)
        for hub in self.hubs:
            x_y = self.on_the_screen(hub.x, hub.y)
            color = self.get_color(hub)
            # Schermo, colore, posizione, raggio, spessore
            pygame.draw.circle(self.screen, color, (x_y), self.radius)
            # Disegna il bordo degli hub
            pygame.draw.circle(self.screen, (0, 0, 0), x_y, self.radius, 2)
            if self.hub_img is not None:
                self.screen.blit(self.hub_img,
                                 self.hub_img.get_rect(center=x_y))
            # Scrive il nome dei droni partendo da 0 una sola volta, poi viene
            # salvato per i turni successivi
            if hub.name not in self.labels:
                self.labels[hub.name] = self.make_label(hub, self.radius)
            label = self.labels[hub.name]
            self.screen.blit(label,
                             label.get_rect(midbottom=(x_y[0],
                                                       x_y[1] - self.radius)))
        # Si rappresentano i droni
        self.animation = min(1.0, self.animation + self.speed)
        half_size = self.drone_size // 2
        prev_pos = self.images[self.previous_turn]
        curr_pos = self.images[self.current_turn]
        for (x0, y0), (x1, y1) in zip(prev_pos, curr_pos):
            x = x0 + (x1 - x0) * self.animation
            y = y0 + (y1 - y0) * self.animation
            px, py = self.on_the_screen(x, y)
            arrived = ((x1, y1) == self.end_pos
                       and (self.animation >= 1.0
                            or (x0, y0) == self.end_pos))
            img = self.drone_img
            if arrived and self.cooler_img is not None:
                img = self.cooler_img
            if img is not None:
                self.screen.blit(img, img.get_rect(center=(px, py)))
            else:
                pygame.draw.circle(self.screen, (255, 0, 255),
                                   (px, py), half_size)
        # Rappresentazione dei turni
        text = f"Turn {self.current_turn}/{len(self.images) - 1}"
        surf = self.turn_font.render(text, True, (255, 255, 255))
        self.screen.blit(surf, (20, 20))

    def on_the_screen(self, x: float, y: float) -> tuple[int, int]:
        x = self.width / 2 + (x - self.center[0]) * self.scale
        y = self.height / 2 + (y - self.center[1]) * self.scale
        return (int(x), int(y))

    def get_color(self, hub: Hub) -> pygame.Color:
        try:
            return pygame.Color(hub.color)
        except ValueError:
            return pygame.Color("Gray")

    def make_label(self, hub: Hub, radius: int) -> pygame.surface.Surface:
        text_color = (0, 0, 0)
        # Larghezza massima: diametro meno un po' di respiro dal bordo
        max_width = radius * 2 - 8
        size = self.font_size
        while True:
            font = pygame.font.SysFont("papyrus", size)
            label = font.render(hub.name, True, text_color)
            # Va bene se entra, oppure se siamo alla dimensione minima
            if label.get_width() <= max_width or size <= 8:
                return label
            size -= 1

    def load_drone_img(self, name: str) -> pygame.surface.Surface | None:
        try:
            img = pygame.image.load(f"images/{name}").convert_alpha()
        except (pygame.error, FileNotFoundError):
            return None
        return pygame.transform.smoothscale(img, (self.drone_size,
                                                  self.drone_size))

    def load_hub_img(self) -> pygame.surface.Surface | None:
        try:
            img = pygame.image.load("images/Ballista.png").convert_alpha()
            # img = pygame.image.load("images/Hub.png").convert_alpha()
        except (pygame.error, FileNotFoundError):
            return None
        return pygame.transform.smoothscale(img, (self.drone_size,
                                                  self.drone_size))

    def set_turn(self, turn: int) -> None:
        if turn == self.current_turn:
            return
        self.previous_turn = self.current_turn
        self.current_turn = turn
        self.animation = 0.0
