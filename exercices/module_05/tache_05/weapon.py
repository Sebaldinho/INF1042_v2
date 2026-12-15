"""Arme de corps à corps : le coup d'épée (katana) du ninja.

Contrairement au shuriken, le coup d'épée ne voyage pas : il suit le ninja pendant
un court instant. Il fait plus de dégâts, touche chaque ennemi une seule fois par
coup et peut renvoyer (détruire) les flèches et les boules de feu.
"""

import pygame

from settings import PLAYER_HEIGHT, SWORD_DAMAGE, SWORD_DURATION, SWORD_REACH


def build_slash_image(progress: float) -> pygame.Surface:
    """Arc de lumière du coup d'épée (tourné vers la droite) selon l'avancement 0..1."""
    w, h = SWORD_REACH, PLAYER_HEIGHT + 12
    image = pygame.Surface((w, h), pygame.SRCALPHA)
    alpha = int(230 * (1 - progress * 0.6))
    rect = pygame.Rect(-w, 0, w * 2, h)
    for i, color in enumerate(((150, 210, 255), (220, 240, 255), (255, 255, 255))):
        arc = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.arc(arc, (*color, alpha), rect.inflate(-i * 8, -i * 8), -1.2, 1.2, 6 - i * 2)
        image.blit(arc, (0, 0))
    # La lame : du ninja vers le bout de l'arc
    blade_y = int(h * (0.25 + 0.5 * progress))
    pygame.draw.line(image, (235, 240, 250), (0, h // 2), (w - 8, blade_y), 3)
    pygame.draw.line(image, (120, 80, 50), (0, h // 2), (6, h // 2 + (blade_y - h // 2) // 8), 4)  # poignée
    return image


class SwordSlash(pygame.sprite.Sprite):
    """Coup d'épée devant le ninja : dure SWORD_DURATION secondes."""

    FRAMES = 4

    def __init__(self, player, damage: float = SWORD_DAMAGE) -> None:
        super().__init__()
        self.owner = player
        self.damage = damage
        self.facing = player.facing
        right = [build_slash_image(i / (self.FRAMES - 1)) for i in range(self.FRAMES)]
        self.frames = right if self.facing > 0 else [pygame.transform.flip(img, True, False) for img in right]
        self.image = self.frames[0]
        self.rect = self.image.get_rect()
        self.timer = SWORD_DURATION
        self.already_hit = set()  # chaque ennemi n'est touché qu'une fois par coup
        self.follow(player)

    def follow(self, player) -> None:
        if self.facing > 0:
            self.rect.midleft = (player.rect.right - 6, player.rect.centery - 2)
        else:
            self.rect.midright = (player.rect.left + 6, player.rect.centery - 2)

    def update(self, dt: float, player) -> None:
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
            return
        progress = 1 - self.timer / SWORD_DURATION
        self.image = self.frames[min(self.FRAMES - 1, int(progress * self.FRAMES))]
        self.follow(player)
