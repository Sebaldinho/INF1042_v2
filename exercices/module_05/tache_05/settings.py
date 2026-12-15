"""Constantes globales du jeu « Ninja Shadow »."""

import os

import pygame

# Fenêtre
WIDTH = 800
HEIGHT = 600
FPS = 60
TITLE = "Ninja Shadow"

# Fichier de sauvegarde : meilleurs scores (un par difficulté) et paramètres
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.json")

# Couleurs de l'interface (R, G, B)
WHITE = (242, 246, 252)
BLACK = (10, 10, 18)
TEXT_COLOR = (242, 246, 252)
MUTED_TEXT_COLOR = (170, 182, 204)
ACCENT_COLOR = (255, 206, 84)
DANGER_COLOR = (235, 72, 72)
SUCCESS_COLOR = (110, 220, 140)
ENERGY_COLOR = (90, 200, 255)
HEART_COLOR = (235, 70, 95)
BOSS_BAR_COLOR = (200, 40, 70)

# Couleurs du ninja
NINJA_SUIT = (34, 36, 56)
NINJA_SUIT_LIGHT = (58, 62, 92)
NINJA_SKIN = (236, 196, 156)
NINJA_BAND = (214, 40, 52)

# Joueur
PLAYER_WIDTH = 32
PLAYER_HEIGHT = 44
PLAYER_SPEED = 280          # pixels par seconde
GRAVITY = 1750              # pixels par seconde²
JUMP_SPEED = -680           # vitesse verticale au moment du saut
DOUBLE_JUMP_SPEED = -600    # deuxième saut (en l'air), un peu plus faible
MAX_FALL_SPEED = 900
KNOCKBACK_SPEED = -420      # petit saut quand le ninja est touché
START_LIVES = 3
MAX_LIVES = 5
INVINCIBILITY_DURATION = 1.5
SHOOT_COOLDOWN = 0.35       # secondes entre deux shurikens
ENERGY_SHOOT_COOLDOWN = 0.12
ENERGY_DURATION = 6.0       # durée du bonus d'énergie
COYOTE_TIME = 0.1           # on peut encore sauter un instant après avoir quitté le bord
JUMP_BUFFER = 0.12          # un saut demandé juste avant d'atterrir est fait à l'atterrissage
KNOCKBACK_X = 300           # recul horizontal quand le ninja est touché
DOUBLE_TAP_WINDOW = 0.25    # deux appuis sur A (ou D) en moins de 0,25 s = dash
DASH_SPEED = 712            # vitesse pendant le dash (pixels par seconde) : 75 % de l'ancienne (950)
DASH_DURATION = 0.17        # le dash dure 0,17 s (environ 120 pixels)
DASH_COOLDOWN = 0.55        # temps avant de pouvoir refaire un dash
FLIP_DURATION = 0.38        # durée du salto pendant le double saut

# Armes (touche E ou bouton en bas à gauche pour changer)
WEAPONS = ["shuriken", "sword"]
WEAPON_NAMES = {"shuriken": "Shuriken", "sword": "Épée"}
SHURIKEN_DAMAGE = 1
SWORD_DAMAGE = 3            # l'épée fait trois fois plus de dégâts qu'un shuriken
SWORD_COOLDOWN = 0.38
ENERGY_SWORD_COOLDOWN = 0.18
SWORD_DURATION = 0.16       # durée du coup d'épée
SWORD_REACH = 54            # portée devant le ninja

# Power-ups (bonus temporaires)
POWERUP_DURATION = 8.0      # vitesse, force et triple shuriken
SHIELD_DURATION = 12.0      # le bouclier dure jusqu'au prochain coup (ou 12 s)
SPEED_BOOST = 1.45          # vitesse x 1,45
RAGE_MULTIPLIER = 2         # dégâts x 2
POWERUP_COLORS = {
    "speed": (120, 230, 120),
    "shield": (110, 190, 255),
    "rage": (255, 90, 70),
    "triple": (240, 220, 120),
}

# Touches : aventure (WASD ou flèches), duel joueur 1 (WASD) et joueur 2 (flèches)
CONTROLS = {
    "adventure": {
        "left": (pygame.K_LEFT, pygame.K_a), "right": (pygame.K_RIGHT, pygame.K_d),
        "jump": (pygame.K_UP, pygame.K_w), "down": (pygame.K_DOWN, pygame.K_s),
        "attack": (pygame.K_SPACE,), "switch": (pygame.K_e, pygame.K_q),
    },
    "p1": {
        "left": (pygame.K_a,), "right": (pygame.K_d,), "jump": (pygame.K_w,), "down": (pygame.K_s,),
        "attack": (pygame.K_SPACE,), "switch": (pygame.K_e,),
    },
    "p2": {
        "left": (pygame.K_LEFT,), "right": (pygame.K_RIGHT,), "jump": (pygame.K_UP,), "down": (pygame.K_DOWN,),
        "attack": (pygame.K_l, pygame.K_RETURN, pygame.K_KP0), "switch": (pygame.K_RSHIFT, pygame.K_KP_PERIOD),
    },
}

# Duel 1v1
DUEL_WINS = 3               # le premier à vaincre l'autre 3 fois gagne
DUEL_HP = 10                # points de vie de chaque ninja au début d'une ronde
DUEL_INVINCIBILITY = 0.5
POWER_HP_BONUS = 2          # à chaque défaite : +2 PV max,
POWER_DAMAGE_BONUS = 0.25   # +25 % de dégâts,
POWER_SPEED_BONUS = 0.08    # +8 % de vitesse
DUEL_EVENT_INTERVAL = 30.0  # un événement toutes les 30 secondes de combat
DUEL_EVENT_DURATION = 8.0
LAVA_WARNING = 2.5          # le sol clignote avant de devenir de la lave
LAVA_DAMAGE = 2
SLOWMO_FACTOR = 0.45        # le temps passe à 45 % de sa vitesse
DUEL_POWERUP_INTERVAL = 7.0
DUEL_POWERUP_LIFETIME = 12.0

# Projectiles
SHURIKEN_SPEED = 620
SHURIKEN_LIFETIME = 1.1     # secondes avant de disparaître
ARROW_SPEED = 360
FIREBALL_SPEED = 300
ENEMY_PROJECTILE_LIFETIME = 3.0

# Points (voir le document de conception, section 6)
SCROLL_POINTS = 10
COIN_POINTS = 5
GUARD_POINTS = 25
BOSS_POINTS = 100
LEVEL_BONUS = 100

# Sol
GROUND_Y = 530
GROUND_HEIGHT = HEIGHT - GROUND_Y

# Modes de difficulté : chaque valeur modifie les niveaux (voir aussi "extras" dans levels.py)
#   lives            vies au départ
#   invincibility    secondes d'invincibilité après un coup
#   enemy_speed      multiplicateur de vitesse des gardes, corbeaux et du boss
#   archer_delay     multiplicateur du délai entre deux flèches (plus petit = plus de flèches)
#   platform_speed   multiplicateur de vitesse des plateformes mobiles
#   boss_hp          points de vie du Shogun
#   boss_attack      multiplicateur du délai entre deux attaques du boss
DIFFICULTIES = {
    "facile": {
        "label": "Facile",
        "description": "5 vies, ennemis lents, boss 10 PV",
        "color": (52, 120, 70),
        "lives": 5,
        "invincibility": 2.0,
        "enemy_speed": 0.75,
        "archer_delay": 1.4,
        "platform_speed": 0.8,
        "boss_hp": 10,
        "boss_attack": 1.35,
    },
    "moyen": {
        "label": "Moyen",
        "description": "3 vies, plus d'ennemis et de pièges",
        "color": (150, 110, 40),
        "lives": 3,
        "invincibility": 1.5,
        "enemy_speed": 1.0,
        "archer_delay": 1.0,
        "platform_speed": 1.0,
        "boss_hp": 16,
        "boss_attack": 1.0,
    },
    "difficile": {
        "label": "Difficile",
        "description": "3 vies, ennemis rapides et nombreux, boss 24 PV",
        "color": (150, 40, 50),
        "lives": 3,
        "invincibility": 1.0,
        "enemy_speed": 1.3,
        "archer_delay": 0.65,
        "platform_speed": 1.25,
        "boss_hp": 24,
        "boss_attack": 0.7,
    },
}
DIFFICULTY_ORDER = ["facile", "moyen", "difficile"]
