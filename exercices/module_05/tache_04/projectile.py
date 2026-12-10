"""Projectile tiré par le joueur; il se supprime hors de l'écran."""

import pygame

from settings import HEIGHT, PROJECTILE_COLOR, WIDTH


class Projectile(pygame.sprite.Sprite):
    def __init__(self, position: tuple[int, int], direction: int) -> None:
        super().__init__()
        self.image = pygame.Surface((18, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, PROJECTILE_COLOR, self.image.get_rect())
        self.rect = self.image.get_rect(center=position)
        self.position = pygame.Vector2(self.rect.topleft)
        self.direction = direction
        self.speed = 570

    def update(self, dt: float) -> None:
        self.position.x += self.direction * self.speed * dt
        self.rect.x = round(self.position.x)
        if self.rect.right < 0 or self.rect.left > WIDTH or self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()
