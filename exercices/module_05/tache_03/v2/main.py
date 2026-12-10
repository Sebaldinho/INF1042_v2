"""Boucle principale de la version 2 : dt et collisions avec des obstacles."""

import pygame

from player import Player
from settings import (
    BACKGROUND_COLOR,
    FPS,
    HEIGHT,
    OBSTACLE_COLOR,
    OBSTACLES,
    TEXT_COLOR,
    TITLE,
    WIDTH,
)


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 28)
    player = Player((70, 70))
    obstacles = [pygame.Rect(obstacle) for obstacle in OBSTACLES]
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000, 0.1)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        player.update(pygame.key.get_pressed(), dt, screen.get_rect(), obstacles)

        screen.fill(BACKGROUND_COLOR)
        for obstacle in obstacles:
            pygame.draw.rect(screen, OBSTACLE_COLOR, obstacle, border_radius=6)
        player.draw(screen)
        label = font.render("Évitez les obstacles : flèches ou WASD", True, TEXT_COLOR)
        screen.blit(label, (20, 20))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
