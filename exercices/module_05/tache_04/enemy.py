"""Ennemi qui patrouille entre deux bornes horizontales."""

import pygame

from settings import ENEMY_COLOR


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x_min: int, x_max: int, y: int) -> None:
        super().__init__()
        self.image = pygame.Surface((36, 36))
        self.image.fill(ENEMY_COLOR)
        self.rect = self.image.get_rect(bottomleft=(x_min, y + 36))
        self.position_x = float(self.rect.x)
        self.x_min = x_min
        self.x_max = x_max
        self.direction = 1
        self.speed = 105

    def update(self, dt: float) -> None:
        self.position_x += self.direction * self.speed * dt
        if self.position_x <= self.x_min:
            self.position_x = float(self.x_min)
            self.direction = 1
        elif self.position_x + self.rect.width >= self.x_max:
            self.position_x = float(self.x_max - self.rect.width)
            self.direction = -1
        self.rect.x = round(self.position_x)
