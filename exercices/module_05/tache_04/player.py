"""Joueur avec gravité, saut, vies et invincibilité temporaire."""

import pygame

from settings import (
    FLOOR_Y,
    GRAVITY,
    INVINCIBILITY_DURATION,
    JUMP_SPEED,
    PLAYER_COLOR,
    PLAYER_SIZE,
    PLAYER_SPEED,
    WIDTH,
)


class Player(pygame.sprite.Sprite):
    def __init__(self, start_position: tuple[int, int]) -> None:
        super().__init__()
        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(self.image, PLAYER_COLOR, self.image.get_rect(), border_radius=8)
        self.rect = self.image.get_rect(midbottom=start_position)
        self.start_position = start_position
        self.position = pygame.Vector2(self.rect.topleft)
        self.velocity_y = 0.0
        self.on_ground = False
        self.facing = 1
        self.lives = 3
        self.invincibility_timer = 0.0

    def jump(self) -> None:
        if self.on_ground:
            self.velocity_y = JUMP_SPEED
            self.on_ground = False

    def update(
        self,
        keys: pygame.key.ScancodeWrapper,
        dt: float,
        platforms: list[pygame.Rect],
    ) -> None:
        self.invincibility_timer = max(0.0, self.invincibility_timer - dt)

        direction_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction_x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction_x += 1
        if direction_x:
            self.facing = direction_x

        self.position.x += direction_x * PLAYER_SPEED * dt
        self.rect.x = round(self.position.x)
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, FLOOR_Y + PLAYER_SIZE))
        self.position.x = float(self.rect.x)

        previous_bottom = self.rect.bottom
        self.velocity_y += GRAVITY * dt
        self.position.y += self.velocity_y * dt
        self.rect.y = round(self.position.y)
        self.on_ground = False

        # Atterrit sur une plateforme seulement en descendant depuis le dessus.
        if self.velocity_y >= 0:
            for platform in platforms:
                if (
                    previous_bottom <= platform.top
                    and self.rect.bottom >= platform.top
                    and self.rect.colliderect(platform)
                ):
                    self.rect.bottom = platform.top
                    self.position.y = float(self.rect.y)
                    self.velocity_y = 0.0
                    self.on_ground = True

        if self.rect.bottom >= FLOOR_Y:
            self.rect.bottom = FLOOR_Y
            self.position.y = float(self.rect.y)
            self.velocity_y = 0.0
            self.on_ground = True

    def take_hit(self) -> bool:
        """Perd une vie si le joueur n'est pas invincible; renvoie True si touché."""
        if self.invincibility_timer > 0 or self.lives <= 0:
            return False

        self.lives -= 1
        self.invincibility_timer = INVINCIBILITY_DURATION
        self.rect.midbottom = self.start_position
        self.position.update(self.rect.topleft)
        self.velocity_y = 0.0
        self.on_ground = True
        return True

    def draw(self, surface: pygame.Surface) -> None:
        # Clignotement pendant la période d'invincibilité.
        if self.invincibility_timer <= 0 or int(self.invincibility_timer * 12) % 2 == 0:
            surface.blit(self.image, self.rect)
