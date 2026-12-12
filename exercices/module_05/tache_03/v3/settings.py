"""Constantes de la version 3 (jeu de plateforme)."""

WIDTH = 800
HEIGHT = 600
FPS = 60
TITLE = "Jeu Pygame — Version 3"

BACKGROUND_COLOR = (20, 26, 40)
GROUND_COLOR = (82, 96, 120)
PLATFORM_COLOR = (101, 126, 155)
PLAYER_COLOR = (85, 185, 255)
ENEMY_COLOR = (242, 103, 96)
PROJECTILE_COLOR = (255, 226, 100)
COLLECTIBLE_COLOR = (255, 196, 71)
TEXT_COLOR = (242, 246, 252)

PLAYER_SIZE = 42
PLAYER_SPEED = 280
GRAVITY = 1750
JUMP_SPEED = -650
INVINCIBILITY_DURATION = 1.5
FLOOR_Y = 530

# Plateformes horizontales (x, y, largeur, hauteur).
PLATFORM_RECTS = (
    (150, 425, 170, 18),
    (445, 345, 180, 18),
)

# Patrouilles ennemies : (x_min, x_max, y du haut de l'ennemi).
ENEMY_PATROLS = (
    (330, 430, FLOOR_Y - 36),
    (185, 260, 425 - 36),
    (485, 580, 345 - 36),
)
