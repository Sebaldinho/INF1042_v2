"""Plateformes fixes, plateformes mobiles (horizontales ou verticales) et pièges (pics).

Chaque niveau a son propre style : « village », « forest » (bambou) ou « castle » (pierre).
"""

import pygame

PLATFORM_HEIGHT = 18

# Couleurs par style : (sol - dessus, sol - remplissage, plateforme, détail de plateforme)
STYLES = {
    "village": ((150, 110, 70), (74, 54, 44), (122, 62, 48), (80, 36, 30)),
    "forest": ((88, 150, 70), (52, 60, 40), (120, 170, 80), (70, 110, 50)),
    "castle": ((140, 140, 150), (64, 62, 72), (118, 118, 130), (80, 80, 92)),
}


class Platform(pygame.sprite.Sprite):
    """Plateforme fixe : le ninja peut atterrir dessus par le haut."""

    def __init__(self, rect: tuple[int, int, int, int], style: str, is_ground: bool = False) -> None:
        super().__init__()
        self.rect = pygame.Rect(rect)
        self.style = style
        self.is_ground = is_ground
        self.dx = 0  # déplacement pendant la dernière image (plateformes mobiles)
        self.dy = 0
        self.image = self._build_ground() if is_ground else self._build_platform()

    def _build_ground(self) -> pygame.Surface:
        top, fill, _, detail = STYLES[self.style]
        image = pygame.Surface(self.rect.size)
        image.fill(fill)
        if self.style == "castle":  # briques de pierre
            for row, y in enumerate(range(10, self.rect.height, 16)):
                pygame.draw.line(image, detail, (0, y), (self.rect.width, y), 2)
                for x in range(-20 + (row % 2) * 20, self.rect.width, 40):
                    pygame.draw.line(image, detail, (x, y), (x, y + 16), 2)
        else:  # petites pierres dans la terre
            for x in range(15, self.rect.width, 47):
                pygame.draw.ellipse(image, detail, (x, 28 + (x * 7) % 25, 12, 7))
        pygame.draw.rect(image, top, (0, 0, self.rect.width, 10))
        return image

    def _build_platform(self) -> pygame.Surface:
        _, _, color, detail = STYLES[self.style]
        image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        w, h = self.rect.size
        if self.style == "village":  # toit de tuiles japonais
            pygame.draw.polygon(image, color, [(0, h), (6, 0), (w - 6, 0), (w, h)])
            for x in range(8, w - 4, 12):
                pygame.draw.line(image, detail, (x, 2), (x, h - 2), 2)
            pygame.draw.rect(image, (200, 70, 60), (4, 0, w - 8, 4))
        elif self.style == "forest":  # tiges de bambou attachées
            pygame.draw.rect(image, color, (0, 2, w, h - 4), border_radius=6)
            pygame.draw.line(image, (170, 210, 120), (4, 5), (w - 4, 5), 2)
            for x in range(14, w, 26):
                pygame.draw.line(image, detail, (x, 2), (x, h - 3), 3)
        else:  # bloc de pierre
            pygame.draw.rect(image, color, image.get_rect(), border_radius=3)
            for x in range(30, w, 30):
                pygame.draw.line(image, detail, (x, 0), (x, h), 2)
            pygame.draw.rect(image, (170, 170, 182), (2, 2, w - 4, 3))
        return image

    def update(self, dt: float) -> None:
        self.dx = 0
        self.dy = 0


class MovingPlatform(Platform):
    """Plateforme qui fait des allers-retours et transporte le ninja.

    axis = "x" : se déplace entre `low` et `high` horizontalement (bord gauche).
    axis = "y" : se déplace entre `low` et `high` verticalement (dessus).
    """

    def __init__(self, x: int, y: int, width: int, low: int, high: int, speed: float, axis: str, style: str) -> None:
        super().__init__((x, y, width, PLATFORM_HEIGHT), style)
        self.low = low
        self.high = high
        self.speed = speed
        self.axis = axis
        self.direction = 1
        self.position = pygame.Vector2(x, y)

    def _build_platform(self) -> pygame.Surface:
        image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(image, (196, 150, 82), image.get_rect(), border_radius=5)
        for x in range(10, self.rect.width - 5, 20):
            pygame.draw.line(image, (140, 98, 44), (x, 4), (x, self.rect.height - 4), 3)
        pygame.draw.rect(image, (110, 74, 34), image.get_rect(), 2, border_radius=5)
        return image

    def update(self, dt: float) -> None:
        old = self.rect.topleft
        if self.axis == "x":
            self.position.x += self.direction * self.speed * dt
            limit_high = self.high - self.rect.width
            if self.position.x <= self.low:
                self.position.x, self.direction = float(self.low), 1
            elif self.position.x >= limit_high:
                self.position.x, self.direction = float(limit_high), -1
        else:
            self.position.y += self.direction * self.speed * dt
            if self.position.y <= self.low:
                self.position.y, self.direction = float(self.low), 1
            elif self.position.y >= self.high:
                self.position.y, self.direction = float(self.high), -1
        self.rect.topleft = (round(self.position.x), round(self.position.y))
        self.dx = self.rect.x - old[0]
        self.dy = self.rect.y - old[1]


class Spikes(pygame.sprite.Sprite):
    """Piège : rangée de pics posés sur le sol. Les toucher fait perdre une vie."""

    HEIGHT = 18

    def __init__(self, x: int, bottom_y: int, width: int) -> None:
        super().__init__()
        self.image = pygame.Surface((width, self.HEIGHT), pygame.SRCALPHA)
        for sx in range(0, width - 7, 14):
            pygame.draw.polygon(self.image, (200, 204, 216), [(sx, self.HEIGHT), (sx + 7, 0), (sx + 14, self.HEIGHT)])
            pygame.draw.line(self.image, (120, 124, 140), (sx + 7, 0), (sx + 10, self.HEIGHT), 2)
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))
        # La zone dangereuse est un peu plus petite que l'image (plus juste pour le joueur).
        self.hitbox = self.rect.inflate(-8, -8).move(0, 4)
