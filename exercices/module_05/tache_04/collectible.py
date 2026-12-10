"""Objet à ramasser pour augmenter le score."""

import pygame

from settings import COLLECTIBLE_COLOR


class Collectible(pygame.sprite.Sprite):
    def __init__(self, position: tuple[int, int]) -> None:
        super().__init__()
        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COLLECTIBLE_COLOR, (12, 12), 11)
        self.rect = self.image.get_rect(center=position)
