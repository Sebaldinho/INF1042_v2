"""Joueur avec déplacement basé sur dt et collisions avec les obstacles."""

import pygame

from settings import PLAYER_COLOR, PLAYER_SIZE, PLAYER_SPEED


class Player:
    def __init__(self, start_position: tuple[int, int]) -> None:
        self.rect = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
        self.rect.center = start_position
        self.position = pygame.Vector2(self.rect.topleft)

    def update(
        self,
        keys: pygame.key.ScancodeWrapper,
        dt: float,
        screen_rect: pygame.Rect,
        obstacles: list[pygame.Rect],
    ) -> None:
        direction = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction.y += 1

        if direction.length_squared() == 0:
            return

        direction = direction.normalize()
        movement = direction * PLAYER_SPEED * dt

        self.position.x += movement.x
        self.rect.x = round(self.position.x)
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle):
                if movement.x > 0:
                    self.rect.right = obstacle.left
                elif movement.x < 0:
                    self.rect.left = obstacle.right
                self.position.x = self.rect.x

        self.position.y += movement.y
        self.rect.y = round(self.position.y)
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle):
                if movement.y > 0:
                    self.rect.bottom = obstacle.top
                elif movement.y < 0:
                    self.rect.top = obstacle.bottom
                self.position.y = self.rect.y

        self.rect.clamp_ip(screen_rect)
        self.position.update(self.rect.topleft)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, PLAYER_COLOR, self.rect, border_radius=8)
