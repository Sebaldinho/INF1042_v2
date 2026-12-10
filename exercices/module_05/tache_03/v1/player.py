"""Joueur clavier de la version 1."""

import pygame

from settings import PLAYER_COLOR, PLAYER_SIZE, PLAYER_SPEED


class Player:
    def __init__(self, start_position: tuple[int, int]) -> None:
        self.rect = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
        self.rect.center = start_position

    def update(self, keys: pygame.key.ScancodeWrapper, screen_rect: pygame.Rect) -> None:
        direction = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction.y += 1

        if direction.length_squared() > 0:
            direction = direction.normalize()
            self.rect.x += round(direction.x * PLAYER_SPEED)
            self.rect.y += round(direction.y * PLAYER_SPEED)

        self.rect.clamp_ip(screen_rect)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, PLAYER_COLOR, self.rect, border_radius=8)
