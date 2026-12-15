"""Le ninja : déplacements, gravité, double saut, armes (shuriken / épée), vies et bonus.

Améliorations des sensations de jeu :
- « coyote time » : on peut encore sauter un court instant après avoir quitté un bord;
- saut mémorisé : un saut demandé juste avant d'atterrir est fait à l'atterrissage;
- recul horizontal quand le ninja est touché (il est repoussé loin du danger).
"""

import math

import pygame

from projectile import Shuriken
from settings import (
    CONTROLS,
    COYOTE_TIME,
    DASH_COOLDOWN,
    DASH_DURATION,
    DASH_SPEED,
    DOUBLE_TAP_WINDOW,
    FLIP_DURATION,
    DOUBLE_JUMP_SPEED,
    ENERGY_DURATION,
    ENERGY_SHOOT_COOLDOWN,
    ENERGY_SWORD_COOLDOWN,
    GRAVITY,
    INVINCIBILITY_DURATION,
    JUMP_BUFFER,
    JUMP_SPEED,
    KNOCKBACK_SPEED,
    KNOCKBACK_X,
    MAX_FALL_SPEED,
    MAX_LIVES,
    NINJA_BAND,
    NINJA_SKIN,
    NINJA_SUIT,
    NINJA_SUIT_LIGHT,
    PLAYER_HEIGHT,
    PLAYER_SPEED,
    PLAYER_WIDTH,
    POWER_DAMAGE_BONUS,
    POWER_SPEED_BONUS,
    POWERUP_COLORS,
    POWERUP_DURATION,
    RAGE_MULTIPLIER,
    SHIELD_DURATION,
    SHOOT_COOLDOWN,
    SHURIKEN_DAMAGE,
    SPEED_BOOST,
    START_LIVES,
    SWORD_COOLDOWN,
    SWORD_DAMAGE,
    SWORD_DURATION,
    WEAPONS,
)
from weapon import SwordSlash


NINJA_COLORS = (NINJA_SUIT, NINJA_SUIT_LIGHT, NINJA_BAND)   # Kage, le ninja du joueur
RIVAL_COLORS = ((128, 24, 34), (176, 50, 60), (236, 236, 240))  # Akai, le ninja rival (duel)


def build_ninja_frame(pose: str, size: tuple[int, int] = (PLAYER_WIDTH, PLAYER_HEIGHT),
                      weapon: str = "shuriken", colors: tuple = NINJA_COLORS) -> pygame.Surface:
    """Dessine le ninja (tourné vers la droite) dans une pose donnée.

    Poses : "idle", "run1", "run2", "jump", "throw".
    Avec l'épée, le katana est porté dans le dos (ou tenu en main pendant le coup).
    colors = (tenue, reflet, bandeau) : permet de dessiner le ninja rival en rouge.
    Le dessin est fait en petits rectangles pour un style « pixel art ».
    """
    w, h = size
    image = pygame.Surface((w, h), pygame.SRCALPHA)
    suit, light, band = colors
    if pose == "tuck":
        return _draw_tuck(image, colors, weapon)
    if pose == "dash":
        return _draw_dash(image, colors, weapon)

    # Katana dans son fourreau, dans le dos (dessiné en premier : derrière le corps)
    if weapon == "sword":
        pygame.draw.line(image, (60, 30, 30), (3, 33), (20, 6), 4)            # fourreau
        if pose != "throw":
            pygame.draw.line(image, (150, 110, 60), (20, 6), (24, 0), 4)      # poignée

    # Bandeau rouge et ses rubans qui flottent derrière la tête
    tail_y = 4 if pose in ("run1", "jump") else 7
    pygame.draw.polygon(image, band, [(10, 6), (0, tail_y), (2, tail_y + 4), (10, 9)])

    # Tête (cagoule) + fente des yeux
    pygame.draw.rect(image, suit, (9, 1, 18, 16), border_radius=5)
    pygame.draw.rect(image, band, (9, 4, 18, 3))
    pygame.draw.rect(image, NINJA_SKIN, (14, 8, 13, 5), border_radius=2)
    pygame.draw.rect(image, (20, 20, 30), (19, 9, 2, 3))
    pygame.draw.rect(image, (20, 20, 30), (24, 9, 2, 3))

    # Corps + ceinture
    pygame.draw.rect(image, suit, (9, 17, 16, 14), border_radius=3)
    pygame.draw.rect(image, light, (11, 18, 4, 10))
    pygame.draw.rect(image, band, (9, 26, 16, 3))

    # Bras
    if pose == "throw":
        pygame.draw.rect(image, suit, (22, 18, 10, 5), border_radius=2)   # bras tendu
        pygame.draw.rect(image, NINJA_SKIN, (29, 18, 3, 5))
        if weapon == "sword":
            pygame.draw.rect(image, (150, 110, 60), (28, 17, 4, 7))      # poignée du katana en main
    elif pose == "run1":
        pygame.draw.rect(image, suit, (22, 19, 6, 9), border_radius=2)
        pygame.draw.rect(image, suit, (5, 20, 6, 8), border_radius=2)
    elif pose == "run2":
        pygame.draw.rect(image, suit, (20, 20, 6, 9), border_radius=2)
        pygame.draw.rect(image, suit, (7, 19, 6, 9), border_radius=2)
    elif pose == "jump":
        pygame.draw.rect(image, suit, (22, 13, 6, 9), border_radius=2)   # bras levé
        pygame.draw.rect(image, suit, (5, 18, 6, 8), border_radius=2)
    else:
        pygame.draw.rect(image, suit, (22, 19, 5, 10), border_radius=2)

    # Jambes
    if pose == "run1":
        pygame.draw.rect(image, suit, (17, 31, 6, 9))
        pygame.draw.rect(image, suit, (20, 38, 8, 5))
        pygame.draw.rect(image, suit, (9, 31, 6, 7))
        pygame.draw.rect(image, suit, (4, 35, 7, 5))
    elif pose == "run2":
        pygame.draw.rect(image, suit, (10, 31, 6, 12))
        pygame.draw.rect(image, suit, (17, 31, 6, 12))
    elif pose == "jump":
        pygame.draw.rect(image, suit, (10, 31, 6, 8))
        pygame.draw.rect(image, suit, (18, 31, 7, 6))
        pygame.draw.rect(image, suit, (21, 34, 6, 5))
    else:
        pygame.draw.rect(image, suit, (10, 31, 6, 12))
        pygame.draw.rect(image, suit, (18, 31, 6, 12))
    # Sandales
    pygame.draw.rect(image, light, (9, h - 2, 8, 2))
    pygame.draw.rect(image, light, (17, h - 2, 8, 2))
    return image


def _draw_tuck(image: pygame.Surface, colors: tuple, weapon: str) -> pygame.Surface:
    """Ninja roulé en boule (genoux contre la poitrine) : cette image tourne pendant le salto."""
    suit, light, band = colors
    if weapon == "sword":
        pygame.draw.line(image, (60, 30, 30), (6, 32), (20, 14), 4)
    pygame.draw.polygon(image, band, [(10, 14), (1, 10), (3, 16), (10, 17)])     # rubans du bandeau
    pygame.draw.rect(image, suit, (9, 9, 18, 15), border_radius=5)               # tête
    pygame.draw.rect(image, band, (9, 12, 18, 3))
    pygame.draw.rect(image, NINJA_SKIN, (14, 16, 13, 5), border_radius=2)
    pygame.draw.rect(image, (20, 20, 30), (19, 17, 2, 3))
    pygame.draw.rect(image, (20, 20, 30), (24, 17, 2, 3))
    pygame.draw.ellipse(image, suit, (7, 22, 22, 16))                           # corps replié
    pygame.draw.rect(image, light, (10, 25, 4, 8))
    pygame.draw.ellipse(image, suit, (17, 24, 12, 10))                          # genoux
    pygame.draw.rect(image, light, (19, 33, 9, 3))                              # pieds
    pygame.draw.rect(image, NINJA_SKIN, (21, 26, 4, 4))                         # main sur les genoux
    pygame.draw.rect(image, band, (8, 30, 14, 3))                               # ceinture
    return image


def _draw_dash(image: pygame.Surface, colors: tuple, weapon: str) -> pygame.Surface:
    """Ninja penché vers l'avant, bras et jambe tendus vers l'arrière (pose du dash)."""
    suit, light, band = colors
    pygame.draw.polygon(image, band, [(13, 7), (0, 3), (0, 6), (13, 10)])       # rubans à l'horizontale
    pygame.draw.polygon(image, band, [(13, 9), (1, 10), (2, 13), (13, 11)])
    if weapon == "sword":
        pygame.draw.line(image, (60, 30, 30), (2, 26), (24, 16), 4)
    pygame.draw.rect(image, suit, (12, 3, 18, 16), border_radius=5)              # tête en avant
    pygame.draw.rect(image, band, (12, 6, 18, 3))
    pygame.draw.rect(image, NINJA_SKIN, (17, 10, 13, 5), border_radius=2)
    pygame.draw.rect(image, (20, 20, 30), (22, 11, 2, 3))
    pygame.draw.rect(image, (20, 20, 30), (27, 11, 2, 3))
    pygame.draw.polygon(image, suit, [(9, 20), (24, 17), (26, 30), (10, 32)])    # corps penché
    pygame.draw.rect(image, light, (12, 21, 4, 9))
    pygame.draw.line(image, band, (10, 28), (25, 26), 3)                         # ceinture
    pygame.draw.line(image, suit, (11, 22), (0, 26), 5)                          # bras vers l'arrière
    pygame.draw.line(image, suit, (22, 21), (31, 24), 5)                         # bras vers l'avant
    pygame.draw.line(image, suit, (12, 31), (1, 38), 6)                          # jambe tendue derrière
    pygame.draw.line(image, suit, (20, 31), (24, 42), 6)                         # jambe d'appui
    pygame.draw.rect(image, light, (21, 41, 8, 2))
    return image


class Player(pygame.sprite.Sprite):
    """Le ninja contrôlé au clavier (ou par l'ordinateur en duel)."""

    POSES = ("idle", "run1", "run2", "jump", "throw", "tuck", "dash")

    def __init__(
        self,
        start_position: tuple[int, int],
        lives: int = START_LIVES,
        invincibility_duration: float = INVINCIBILITY_DURATION,
        colors: tuple = NINJA_COLORS,
        controls: dict | None = None,
    ) -> None:
        super().__init__()
        self.controls = controls or CONTROLS["adventure"]  # touches utilisées par ce ninja
        self.power = 0               # duel : +1 à chaque défaite (plus fort, plus rapide)
        self.buffs: dict[str, float] = {}  # power-ups actifs : nom -> secondes restantes
        # Images : frames[arme][direction][pose]
        self.frames = {}
        for weapon in WEAPONS:
            right = {pose: build_ninja_frame(pose, weapon=weapon, colors=colors) for pose in self.POSES}
            left = {pose: pygame.transform.flip(img, True, False) for pose, img in right.items()}
            self.frames[weapon] = {1: right, -1: left}
        self.weapon = "shuriken"
        self.facing = 1
        self.image = self.frames[self.weapon][1]["idle"]
        self.rect = self.image.get_rect(midbottom=start_position)
        self.position = pygame.Vector2(self.rect.topleft)
        self.velocity_y = 0.0
        self.knockback_x = 0.0       # recul horizontal (diminue tout seul)
        self.on_ground = False
        self.ground_platform = None  # plateforme sous le ninja (pour être transporté)
        self.jumps_left = 2          # saut + double saut
        self.coyote_timer = 0.0
        self.jump_buffer = 0.0
        self.lives = lives
        self.invincibility_duration = invincibility_duration
        self.invincibility_timer = 0.0
        self.drop_timer = 0.0        # > 0 : le ninja traverse les plateformes (touche S)
        self.drop_platform = None
        self.shoot_timer = 0.0
        self.throw_timer = 0.0       # durée d'affichage de la pose d'attaque
        self.energy_timer = 0.0      # bonus d'énergie actif
        self.anim_time = 0.0
        self.moving = False
        self.landed = False          # vrai pendant l'image où le ninja atterrit (son, poussière)
        # Dash : deux appuis rapides sur gauche (ou droite)
        self.tap_direction = 0
        self.tap_timer = 0.0         # > 0 : on attend le deuxième appui
        self.dash_timer = 0.0        # > 0 : dash en cours
        self.dash_direction = 0
        self.dash_cooldown = 0.0
        self.air_dash_ready = True   # un seul dash en l'air avant de retoucher le sol
        self.trail: list[list] = []  # images fantômes laissées derrière le dash : [image, rect, alpha]
        # Salto pendant le double saut
        self.flip_timer = 0.0

    # ----------------------------------------------------------- propriétés
    @property
    def is_invincible(self) -> bool:
        # Pendant un dash, le ninja passe à travers les coups (comme une esquive).
        return self.invincibility_timer > 0 or self.dash_timer > 0

    @property
    def is_dashing(self) -> bool:
        return self.dash_timer > 0

    @property
    def is_flipping(self) -> bool:
        return self.flip_timer > 0

    @property
    def has_energy(self) -> bool:
        return self.energy_timer > 0

    def has_buff(self, name: str) -> bool:
        return self.buffs.get(name, 0) > 0

    @property
    def speed_multiplier(self) -> float:
        boost = SPEED_BOOST if self.has_buff("speed") else 1.0
        return boost * (1 + POWER_SPEED_BONUS * self.power)

    @property
    def damage_multiplier(self) -> float:
        rage = RAGE_MULTIPLIER if self.has_buff("rage") else 1
        return rage * (1 + POWER_DAMAGE_BONUS * self.power)

    def add_buff(self, name: str) -> None:
        """Active un power-up : vitesse, bouclier, force (rage) ou triple shuriken."""
        self.buffs[name] = SHIELD_DURATION if name == "shield" else POWERUP_DURATION

    def face(self, direction: int) -> None:
        """Se tourne vers la gauche (-1) ou la droite (1) sans bouger (utilisé par l'ordinateur)."""
        if direction and self.throw_timer == 0:
            self.facing = 1 if direction > 0 else -1

    def pressed(self, keys, action: str) -> bool:
        """Vrai si une des touches de cette action est enfoncée pour ce ninja."""
        return any(keys[key] for key in self.controls[action])

    # -------------------------------------------------------------- actions
    def respawn(self, position: tuple[int, int]) -> None:
        """Replace le ninja à une position sans changer ses vies."""
        self.rect.midbottom = position
        self.position.update(self.rect.topleft)
        self.velocity_y = 0.0
        self.knockback_x = 0.0
        self.on_ground = False
        self.ground_platform = None
        self.jumps_left = 2
        self.coyote_timer = 0.0
        self.jump_buffer = 0.0

    def jump(self) -> str | None:
        """Saute depuis le sol, ou fait un double saut en l'air.

        Renvoie "jump", "double_jump" ou None (pas de saut possible).
        """
        if self.on_ground or self.coyote_timer > 0:
            self.velocity_y = JUMP_SPEED
            self.jumps_left = 1
            kind = "jump"
        elif self.jumps_left > 0:
            self.velocity_y = DOUBLE_JUMP_SPEED
            self.jumps_left = 0
            self.flip_timer = FLIP_DURATION  # le ninja fait un salto
            self.dash_timer = 0.0
            kind = "double_jump"
        else:
            return None
        self.on_ground = False
        self.ground_platform = None
        self.coyote_timer = 0.0
        self.jump_buffer = 0.0
        self.dash_timer = 0.0  # sauter arrête le dash
        return kind

    def request_jump(self) -> str | None:
        """Touche de saut : saute tout de suite, sinon s'en souvient un court instant."""
        kind = self.jump()
        if kind is None:
            self.jump_buffer = JUMP_BUFFER
        return kind

    def tap(self, direction: int) -> bool:
        """Appui sur gauche (-1) ou droite (1). Deux appuis rapides dans le même sens = dash.

        Renvoie True si un dash commence.
        """
        if self.tap_timer > 0 and self.tap_direction == direction:
            self.tap_timer = 0.0
            return self.dash(direction)
        self.tap_direction = direction
        self.tap_timer = DOUBLE_TAP_WINDOW
        return False

    def dash(self, direction: int) -> bool:
        """Fonce horizontalement pendant un court instant (sans tomber). Renvoie True si réussi."""
        if self.dash_cooldown > 0 or self.dash_timer > 0 or (not self.on_ground and not self.air_dash_ready):
            return False
        if not self.on_ground:
            self.air_dash_ready = False
        self.dash_direction = 1 if direction > 0 else -1
        self.facing = self.dash_direction
        self.dash_timer = DASH_DURATION
        self.dash_cooldown = DASH_COOLDOWN
        self.knockback_x = 0.0
        self.velocity_y = 0.0
        self.flip_timer = 0.0
        return True

    def drop_down(self) -> bool:
        """Descend à travers la plateforme (pas le sol) sur laquelle se tient le ninja."""
        platform = self.ground_platform
        if not self.on_ground or platform is None or platform.is_ground:
            return False
        self.drop_platform = platform
        self.drop_timer = 0.25
        self.on_ground = False
        self.ground_platform = None
        self.coyote_timer = 0.0
        self.position.y += 3  # passe juste sous le dessus de la plateforme
        self.rect.y = round(self.position.y)
        return True

    def switch_weapon(self) -> str:
        """Passe à l'arme suivante (shuriken ↔ épée) et renvoie son nom."""
        self.weapon = WEAPONS[(WEAPONS.index(self.weapon) + 1) % len(WEAPONS)]
        self.shoot_timer = min(self.shoot_timer, 0.1)
        return self.weapon

    def attack(self) -> list:
        """Attaque avec l'arme choisie; renvoie la liste des attaques créées (vide en recharge).

        L'épée fait 3 dégâts, le shuriken 1 (multipliés par la force et le power-up rage).
        Avec le power-up « triple », trois shurikens partent en éventail.
        """
        if self.shoot_timer > 0:
            return []
        if self.weapon == "sword":
            self.shoot_timer = ENERGY_SWORD_COOLDOWN if self.has_energy else SWORD_COOLDOWN
            self.throw_timer = SWORD_DURATION
            return [SwordSlash(self, SWORD_DAMAGE * self.damage_multiplier)]
        self.shoot_timer = ENERGY_SHOOT_COOLDOWN if self.has_energy else SHOOT_COOLDOWN
        self.throw_timer = 0.15
        start = (self.rect.right if self.facing > 0 else self.rect.left, self.rect.top + 20)
        angles = (-12, 0, 12) if self.has_buff("triple") else (0,)
        damage = SHURIKEN_DAMAGE * self.damage_multiplier
        return [Shuriken(start, self.facing, angle, damage, self) for angle in angles]

    def carry(self, dx: int, dy: int) -> None:
        """Déplace le ninja avec la plateforme mobile sur laquelle il se tient."""
        self.position.x += dx
        self.position.y += dy
        self.rect.topleft = (round(self.position.x), round(self.position.y))

    def gain_life(self) -> bool:
        if self.lives >= MAX_LIVES:
            return False
        self.lives += 1
        return True

    def gain_energy(self) -> None:
        self.energy_timer = ENERGY_DURATION

    def push_back(self, source_x: float | None, strength: float = 1.0) -> None:
        """Recul : petit saut et poussée à l'opposé du danger (source_x)."""
        direction = -self.facing if source_x is None else (1 if self.rect.centerx >= source_x else -1)
        self.knockback_x = direction * KNOCKBACK_X * strength
        self.velocity_y = KNOCKBACK_SPEED
        self.on_ground = False
        self.ground_platform = None

    def block_with_shield(self, source_x: float | None) -> bool:
        """Le bouclier absorbe le coup (et disparaît); renvoie True s'il l'a absorbé."""
        if not self.has_buff("shield"):
            return False
        self.buffs["shield"] = 0
        self.invincibility_timer = 0.6
        self.push_back(source_x, 0.5)
        return True

    def take_hit(self, source_x: float | None = None) -> str | None:
        """Aventure : perd une vie si le ninja n'est pas invincible.

        Renvoie "hurt" (vie perdue), "blocked" (bouclier) ou None (invincible).
        source_x : position horizontale du danger; le ninja est repoussé à l'opposé.
        """
        if self.is_invincible or self.lives <= 0:
            return None
        if self.block_with_shield(source_x):
            return "blocked"
        self.lives -= 1
        self.invincibility_timer = self.invincibility_duration
        self.push_back(source_x)
        return "hurt"

    def fall(self, respawn_position: tuple[int, int]) -> None:
        """Chute dans un trou : perd une vie et réapparaît au dernier point de contrôle."""
        self.lives -= 1
        self.respawn(respawn_position)
        self.invincibility_timer = self.invincibility_duration

    # ---------------------------------------------------------- mise à jour
    def update(self, keys: pygame.key.ScancodeWrapper, dt: float, platforms: list, level_width: int) -> None:
        self.invincibility_timer = max(0.0, self.invincibility_timer - dt)
        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        self.throw_timer = max(0.0, self.throw_timer - dt)
        self.energy_timer = max(0.0, self.energy_timer - dt)
        self.coyote_timer = max(0.0, self.coyote_timer - dt)
        self.jump_buffer = max(0.0, self.jump_buffer - dt)
        self.drop_timer = max(0.0, self.drop_timer - dt)
        if self.drop_timer == 0:
            self.drop_platform = None
        for name in list(self.buffs):  # les power-ups s'épuisent
            self.buffs[name] -= dt
            if self.buffs[name] <= 0:
                del self.buffs[name]
        self.tap_timer = max(0.0, self.tap_timer - dt)
        self.dash_cooldown = max(0.0, self.dash_cooldown - dt)
        self.flip_timer = max(0.0, self.flip_timer - dt)
        for ghost in self.trail:  # les fantômes du dash s'effacent
            ghost[2] -= 600 * dt
        self.trail = [ghost for ghost in self.trail if ghost[2] > 0]

        # Déplacement horizontal (le contrôle est réduit pendant un fort recul)
        direction_x = 0
        if self.pressed(keys, "left"):
            direction_x -= 1
        if self.pressed(keys, "right"):
            direction_x += 1
        if direction_x and self.throw_timer == 0:
            self.facing = direction_x
        self.moving = direction_x != 0
        control = 0.35 if abs(self.knockback_x) > 80 else 1.0

        speed = PLAYER_SPEED * self.speed_multiplier
        if self.dash_timer > 0:
            # Dash : vitesse très élevée dans une seule direction, les touches sont ignorées
            self.dash_timer = max(0.0, self.dash_timer - dt)
            self.facing = self.dash_direction
            self.position.x += self.dash_direction * DASH_SPEED * self.speed_multiplier * dt
            self.trail.append([self.image, self.rect.copy(), 150])
        else:
            self.position.x += (direction_x * speed * control + self.knockback_x) * dt
        self.knockback_x *= max(0.0, 1 - 7 * dt)
        if abs(self.knockback_x) < 5:
            self.knockback_x = 0.0
        self.position.x = max(0.0, min(self.position.x, level_width - self.rect.width))
        self.rect.x = round(self.position.x)

        # Gravité : velocity_y += GRAVITY * dt
        was_on_ground = self.on_ground
        previous_bottom = self.rect.bottom
        if self.dash_timer > 0:
            self.velocity_y = 0.0  # pas de chute pendant le dash
        else:
            self.velocity_y = min(self.velocity_y + GRAVITY * dt, MAX_FALL_SPEED)
        self.position.y += self.velocity_y * dt
        self.rect.y = round(self.position.y)
        self.on_ground = False
        self.ground_platform = None

        # Atterrit sur une plateforme seulement en descendant depuis le dessus.
        if self.velocity_y >= 0:
            for platform in platforms:
                if platform is self.drop_platform:
                    continue  # on est en train de descendre à travers celle-ci
                if (
                    previous_bottom <= platform.rect.top + 2
                    and self.rect.bottom >= platform.rect.top
                    and self.rect.right > platform.rect.left + 4
                    and self.rect.left < platform.rect.right - 4
                ):
                    self.rect.bottom = platform.rect.top
                    self.position.y = float(self.rect.y)
                    self.velocity_y = 0.0
                    self.on_ground = True
                    self.ground_platform = platform
                    self.jumps_left = 2
                    break

        self.landed = self.on_ground and not was_on_ground
        if self.on_ground:
            self.air_dash_ready = True
            if self.landed:
                self.flip_timer = 0.0  # le salto s'arrête à l'atterrissage
        if was_on_ground and not self.on_ground and self.velocity_y >= 0:
            self.coyote_timer = COYOTE_TIME  # vient de quitter un bord sans sauter
        if self.on_ground and self.jump_buffer > 0:
            self.jump()  # saut demandé juste avant d'atterrir
            self.landed = False

        self._animate(dt)

    def _animate(self, dt: float) -> None:
        self.anim_time += dt
        if self.dash_timer > 0:
            pose = "dash"
        elif self.throw_timer > 0:
            pose = "throw"
        elif self.flip_timer > 0:
            pose = "tuck"     # roulé en boule : l'image tourne dans draw()
        elif not self.on_ground:
            pose = "jump"
        elif self.moving:
            pose = "run1" if int(self.anim_time * 10) % 2 == 0 else "run2"
        else:
            pose = "idle"
        self.image = self.frames[self.weapon][self.facing][pose]

    def current_image(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Image à afficher et sa position (dans le monde).

        Pendant le salto, l'image roulée en boule tourne d'un tour complet vers l'avant.
        Le rectangle de collision, lui, ne change pas.
        """
        if self.flip_timer <= 0:
            return self.image, self.rect
        progress = 1 - self.flip_timer / FLIP_DURATION
        angle = -self.facing * 360 * min(1.0, progress * 1.15)  # sens horaire si le ninja va à droite
        rotated = pygame.transform.rotate(self.image, angle)
        return rotated, rotated.get_rect(center=self.rect.center)

    def draw(self, surface: pygame.Surface, camera_x: int) -> None:
        # Fantômes laissés par le dash (dessinés même pendant le clignotement)
        for image, rect, alpha in self.trail:
            ghost = image.copy()
            ghost.fill((150, 200, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)  # teinte bleutée
            ghost.set_alpha(int(alpha))
            surface.blit(ghost, rect.move(-camera_x, 0))
        if self.is_dashing:  # traits de vitesse
            for i, dy in enumerate((10, 22, 34)):
                x = self.rect.centerx - camera_x - self.dash_direction * (28 + i * 6)
                y = self.rect.top + dy
                pygame.draw.line(surface, (230, 240, 255), (x, y), (x - self.dash_direction * (26 - i * 4), y), 2)
        # Clignotement pendant la période d'invincibilité.
        if self.invincibility_timer > 0 and int(self.invincibility_timer * 12) % 2 == 1:
            return
        image, world_rect = self.current_image()
        position = world_rect.move(-camera_x, 0)
        if self.flip_timer > 0:  # petit arc de vent autour du salto
            arc = pygame.Surface((60, 60), pygame.SRCALPHA)
            progress = 1 - self.flip_timer / FLIP_DURATION
            start = -self.facing * progress * 2 * math.pi
            pygame.draw.arc(arc, (255, 255, 255, 120), arc.get_rect().inflate(-4, -4),
                            min(start, start + 2), max(start, start + 2), 2)
            surface.blit(arc, arc.get_rect(center=position.center))
        body = self.rect.move(-camera_x, 0)  # position du corps (sans la rotation du salto)
        pulse = abs(math.sin(self.anim_time * 7))
        auras = []
        if self.has_energy:
            auras.append((90, 200, 255))                 # énergie : bleu
        if self.has_buff("rage"):
            auras.append(POWERUP_COLORS["rage"])         # force : rouge
        if self.has_buff("speed"):
            auras.append(POWERUP_COLORS["speed"])        # vitesse : vert
        if self.has_buff("triple"):
            auras.append(POWERUP_COLORS["triple"])       # triple shuriken : jaune
        for i, color in enumerate(auras):
            grow = 16 + i * 6
            aura = pygame.Surface((self.rect.width + grow, self.rect.height + grow), pygame.SRCALPHA)
            pygame.draw.ellipse(aura, (*color, 60 + int(40 * pulse)), aura.get_rect())
            surface.blit(aura, body.move(-grow // 2, -grow // 2))
        if self.has_buff("speed") and self.moving and not self.is_dashing:   # traînée de vitesse
            for k in range(1, 4):
                ghost = self.image.copy()
                ghost.set_alpha(70 - k * 18)
                surface.blit(ghost, body.move(-self.facing * k * 7, 0))
        surface.blit(image, position)
        if self.has_buff("shield"):                  # bulle du bouclier
            radius = 34
            bubble = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(bubble, (*POWERUP_COLORS["shield"], 50), (radius, radius), radius)
            pygame.draw.circle(bubble, (*POWERUP_COLORS["shield"], 150 + int(80 * pulse)), (radius, radius), radius, 2)
            surface.blit(bubble, (body.centerx - radius, body.centery - radius))
