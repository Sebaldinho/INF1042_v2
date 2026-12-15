"""Projectiles : shuriken du ninja, flèche de l'archer et boule de feu du boss."""

import math

import pygame

from settings import (
    ARROW_SPEED,
    ENEMY_PROJECTILE_LIFETIME,
    FIREBALL_SPEED,
    SHURIKEN_DAMAGE,
    SHURIKEN_LIFETIME,
    SHURIKEN_SPEED,
)


class Projectile(pygame.sprite.Sprite):
    """Classe de base : avance en ligne droite et disparaît après `lifetime` secondes."""

    blocked_by_platforms = True  # s'arrête en touchant une plateforme

    def __init__(self, center: tuple[float, float], velocity: pygame.Vector2, lifetime: float) -> None:
        super().__init__()
        self.base_image = self._build_image()
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(round(center[0]), round(center[1])))
        self.position = pygame.Vector2(center)
        self.velocity = pygame.Vector2(velocity)
        self.lifetime = lifetime

    def _build_image(self) -> pygame.Surface:  # redéfinie dans les classes filles
        raise NotImplementedError

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.rect.center = (round(self.position.x), round(self.position.y))
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()


class Shuriken(Projectile):
    """Étoile du ninja : tourne sur elle-même pendant son vol.

    angle : inclinaison du lancer en degrés (utilisée par le power-up triple shuriken).
    owner : le ninja qui l'a lancé (en duel, il ne peut pas se toucher lui-même).
    """

    def __init__(self, center: tuple[float, float], direction: int, angle: float = 0.0,
                 damage: float = SHURIKEN_DAMAGE, owner=None) -> None:
        velocity = pygame.Vector2(direction * SHURIKEN_SPEED, 0).rotate(angle * direction)
        super().__init__(center, velocity, SHURIKEN_LIFETIME)
        self.angle = 0.0
        self.direction = direction
        self.damage = damage
        self.owner = owner

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((20, 20), pygame.SRCALPHA)
        points = []
        for i in range(8):  # étoile à 4 branches : alternance pointe / creux
            radius = 9 if i % 2 == 0 else 3
            angle = i * math.pi / 4
            points.append((10 + math.cos(angle) * radius, 10 + math.sin(angle) * radius))
        pygame.draw.polygon(image, (200, 206, 220), points)
        pygame.draw.polygon(image, (110, 116, 134), points, 1)
        pygame.draw.circle(image, (40, 42, 56), (10, 10), 2)
        return image

    def update(self, dt: float) -> None:
        super().update(dt)
        self.angle = (self.angle - self.direction * 900 * dt) % 360
        center = self.rect.center
        self.image = pygame.transform.rotate(self.base_image, self.angle)
        self.rect = self.image.get_rect(center=center)


class Arrow(Projectile):
    """Flèche de l'archer : visée vers le ninja, elle passe au-dessus des plateformes."""

    blocked_by_platforms = False

    def __init__(self, center: tuple[float, float], target: tuple[float, float]) -> None:
        direction = pygame.Vector2(target) - pygame.Vector2(center)
        if direction.length_squared() == 0:
            direction = pygame.Vector2(1, 0)
        super().__init__(center, direction.normalize() * ARROW_SPEED, ENEMY_PROJECTILE_LIFETIME)
        # Tourne l'image pour que la pointe suive la direction du tir
        self.image = pygame.transform.rotate(self.base_image, -direction.as_polar()[1])
        self.rect = self.image.get_rect(center=self.rect.center)

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((26, 8), pygame.SRCALPHA)
        pygame.draw.line(image, (150, 110, 70), (2, 4), (20, 4), 2)            # bois
        pygame.draw.polygon(image, (210, 214, 224), [(20, 0), (26, 4), (20, 8)])  # pointe
        pygame.draw.line(image, (230, 230, 230), (0, 1), (5, 4), 2)            # plumes
        pygame.draw.line(image, (230, 230, 230), (0, 7), (5, 4), 2)
        return image


class Fireball(Projectile):
    """Boule de feu du boss : visée vers le ninja, elle pulse en volant."""

    def __init__(self, center: tuple[float, float], target: tuple[float, float], angle_offset: float = 0) -> None:
        direction = pygame.Vector2(target) - pygame.Vector2(center)
        if direction.length_squared() == 0:
            direction = pygame.Vector2(-1, 0)
        velocity = direction.normalize().rotate(angle_offset) * FIREBALL_SPEED
        super().__init__(center, velocity, ENEMY_PROJECTILE_LIFETIME)
        self.time = 0.0

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((22, 22), pygame.SRCALPHA)
        pygame.draw.circle(image, (255, 90, 40), (11, 11), 10)
        pygame.draw.circle(image, (255, 170, 60), (11, 11), 7)
        pygame.draw.circle(image, (255, 240, 170), (11, 11), 3)
        return image

    def update(self, dt: float) -> None:
        super().update(dt)
        self.time += dt
        scale = 1 + 0.15 * math.sin(self.time * 20)
        center = self.rect.center
        size = round(22 * scale)
        self.image = pygame.transform.smoothscale(self.base_image, (size, size))
        self.rect = self.image.get_rect(center=center)
