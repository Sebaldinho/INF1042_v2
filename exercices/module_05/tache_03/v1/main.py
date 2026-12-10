"""Boucle principale de la version 1 : déplacement au clavier et FPS fixes."""

import pygame

from player import Player
from settings import BACKGROUND_COLOR, FPS, HEIGHT, TEXT_COLOR, TITLE, WIDTH


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 28)
    player = Player((WIDTH // 2, HEIGHT // 2))
    running = True

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        player.update(pygame.key.get_pressed(), screen.get_rect())

        screen.fill(BACKGROUND_COLOR)
        player.draw(screen)
        label = font.render("Déplacement : flèches ou WASD", True, TEXT_COLOR)
        screen.blit(label, (20, 20))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
