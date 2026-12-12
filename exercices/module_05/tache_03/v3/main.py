"""Boucle principale de la version 3 : saut, tirs, ennemis, vies et collectibles."""

import pygame

from collectible import Collectible
from enemy import Enemy
from player import Player
from projectile import Projectile
from settings import (
    BACKGROUND_COLOR,
    COLLECTIBLE_COLOR,
    ENEMY_PATROLS,
    FLOOR_Y,
    FPS,
    GROUND_COLOR,
    HEIGHT,
    PLATFORM_COLOR,
    PLATFORM_RECTS,
    TEXT_COLOR,
    TITLE,
    WIDTH,
)


def create_enemies() -> pygame.sprite.Group:
    enemies = pygame.sprite.Group()
    for x_min, x_max, y in ENEMY_PATROLS:
        enemies.add(Enemy(x_min, x_max, y))
    return enemies


def create_collectibles() -> pygame.sprite.Group:
    positions = ((115, 475), (235, 385), (385, 475), (525, 305), (700, 475))
    return pygame.sprite.Group(*(Collectible(position) for position in positions))


def draw_hud(screen: pygame.Surface, font: pygame.font.Font, player: Player, score: int) -> None:
    text = font.render(
        f"Vies : {player.lives}     Score : {score}     Espace : tirer | ↑/W : sauter",
        True,
        TEXT_COLOR,
    )
    screen.blit(text, (18, 16))


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 26)
    large_font = pygame.font.Font(None, 54)

    platforms = [pygame.Rect(rect) for rect in PLATFORM_RECTS]
    player = Player((70, FLOOR_Y))
    enemies = create_enemies()
    projectiles = pygame.sprite.Group()
    collectibles = create_collectibles()
    score = 0
    game_over = False
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000, 0.1)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w) and not game_over:
                    player.jump()
                elif event.key == pygame.K_SPACE and not game_over:
                    start_x = player.rect.right if player.facing > 0 else player.rect.left
                    projectiles.add(Projectile((start_x, player.rect.centery), player.facing))
                elif event.key == pygame.K_r and game_over:
                    player = Player((70, FLOOR_Y))
                    enemies = create_enemies()
                    projectiles.empty()
                    collectibles = create_collectibles()
                    score = 0
                    game_over = False

        if not game_over:
            player.update(pygame.key.get_pressed(), dt, platforms)
            enemies.update(dt)
            projectiles.update(dt)

            for projectile in list(projectiles):
                hits = pygame.sprite.spritecollide(projectile, enemies, True)
                if hits:
                    projectile.kill()
                    score += 25 * len(hits)

            collected = pygame.sprite.spritecollide(player, collectibles, True)
            score += 10 * len(collected)

            if pygame.sprite.spritecollide(player, enemies, False):
                player.take_hit()
                if player.lives <= 0:
                    game_over = True

        screen.fill(BACKGROUND_COLOR)
        pygame.draw.rect(screen, GROUND_COLOR, (0, FLOOR_Y, WIDTH, HEIGHT - FLOOR_Y))
        for platform in platforms:
            pygame.draw.rect(screen, PLATFORM_COLOR, platform, border_radius=5)

        collectibles.draw(screen)
        enemies.draw(screen)
        projectiles.draw(screen)
        player.draw(screen)
        draw_hud(screen, font, player, score)

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 165))
            screen.blit(overlay, (0, 0))
            title = large_font.render("Fin de la partie", True, TEXT_COLOR)
            prompt = font.render("Appuyez sur R pour recommencer", True, TEXT_COLOR)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 24)))
            screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 24)))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
