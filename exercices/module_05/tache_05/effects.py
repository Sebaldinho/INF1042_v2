"""Effets visuels : particules (impacts, fumée) et textes flottants (« +25 »)."""

import random

import pygame


class Particle(pygame.sprite.Sprite):
    """Petit carré qui jaillit, retombe et disparaît."""

    def __init__(self, center: tuple[int, int], color: tuple, speed: float = 220, gravity: float = 600) -> None:
        super().__init__()
        size = random.randint(3, 6)
        self.image = pygame.Surface((size, size))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=center)
        self.position = pygame.Vector2(center)
        self.velocity = pygame.Vector2(random.uniform(0.3, 1.0) * speed, 0).rotate(random.uniform(0, 360))
        self.gravity = gravity
        self.lifetime = random.uniform(0.3, 0.6)

    def update(self, dt: float) -> None:
        self.velocity.y += self.gravity * dt
        self.position += self.velocity * dt
        self.rect.center = (round(self.position.x), round(self.position.y))
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()


class FloatingText(pygame.sprite.Sprite):
    """Texte qui monte et s'efface (points gagnés, messages)."""

    font = None

    def __init__(self, text: str, center: tuple[int, int], color: tuple) -> None:
        super().__init__()
        if FloatingText.font is None:
            FloatingText.font = pygame.font.Font(None, 26)
        self.base_image = FloatingText.font.render(text, True, color)
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=center)
        self.position_y = float(self.rect.y)
        self.lifetime = self.max_lifetime = 0.9

    def update(self, dt: float) -> None:
        self.position_y -= 45 * dt
        self.rect.y = round(self.position_y)
        self.lifetime -= dt
        self.image = self.base_image.copy()
        self.image.set_alpha(max(0, int(255 * self.lifetime / self.max_lifetime)))
        if self.lifetime <= 0:
            self.kill()


def burst(group: pygame.sprite.Group, center: tuple[int, int], color: tuple, count: int = 12, speed: float = 220) -> None:
    """Ajoute une explosion de particules au groupe."""
    for _ in range(count):
        group.add(Particle(center, color, speed))


def dash_dust(group: pygame.sprite.Group, ninja) -> None:
    """Nuage de poussière projeté vers l'arrière au début d'un dash."""
    x = ninja.rect.centerx - ninja.dash_direction * 14
    for _ in range(10):
        particle = Particle((x, ninja.rect.bottom - 4), (210, 200, 180), 120, 200)
        particle.velocity.x = -ninja.dash_direction * random.uniform(80, 260)
        particle.velocity.y = random.uniform(-90, -10)
        group.add(particle)
