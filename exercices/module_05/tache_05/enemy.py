"""Ennemis : garde samouraï, ennemi volant (corbeau), archer et boss final.

Toutes les classes héritent de Enemy, qui gère les points de vie, le
clignotement blanc quand l'ennemi est touché et le choix de l'image.
"""

import math

import pygame

from projectile import Arrow, Fireball
from settings import BOSS_POINTS, GUARD_POINTS


def white_silhouette(image: pygame.Surface) -> pygame.Surface:
    """Copie blanche d'une image (utilisée pour le flash quand l'ennemi est touché)."""
    return pygame.mask.from_surface(image).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))


class Enemy(pygame.sprite.Sprite):
    """Classe de base de tous les ennemis."""

    points = GUARD_POINTS
    max_hp = 1

    def __init__(self) -> None:
        super().__init__()
        right = self._build_frames()                       # liste d'images tournées à droite
        left = [pygame.transform.flip(img, True, False) for img in right]
        self.frames = {1: right, -1: left}
        self.flash_frames = {d: [white_silhouette(img) for img in imgs] for d, imgs in self.frames.items()}
        self.facing = 1
        self.frame_index = 0
        self.image = self.frames[1][0]
        self.rect = self.image.get_rect()
        self.hp = self.max_hp
        self.hurt_timer = 0.0
        self.anim_time = 0.0

    def _build_frames(self) -> list[pygame.Surface]:  # redéfinie dans chaque classe fille
        raise NotImplementedError

    def take_damage(self, amount: int = 1) -> bool:
        """Retire des points de vie; renvoie True si l'ennemi est vaincu."""
        self.hp -= amount
        self.hurt_timer = 0.12
        return self.hp <= 0

    def _tick(self, dt: float) -> None:
        self.anim_time += dt
        self.hurt_timer = max(0.0, self.hurt_timer - dt)

    def _refresh_image(self) -> None:
        frames = self.flash_frames if self.hurt_timer > 0 else self.frames
        self.image = frames[self.facing][self.frame_index]

    def draw_extra(self, surface: pygame.Surface, camera_x: int) -> None:
        """Dessins supplémentaires (ex. « ! » d'alerte). Rien par défaut."""


class SamuraiGuard(Enemy):
    """Garde samouraï : patrouille entre deux bornes et fonce vers le ninja s'il le voit."""

    VISION_RANGE = 230

    def __init__(self, x_min: int, x_max: int, bottom_y: int, speed: float) -> None:
        super().__init__()
        self.rect.bottomleft = (x_min, bottom_y)
        self.position_x = float(self.rect.x)
        self.x_min = x_min
        self.x_max = x_max
        self.speed = speed
        self.alerted = False

    def _build_frames(self) -> list[pygame.Surface]:
        frames = []
        for step in range(2):
            image = pygame.Surface((36, 44), pygame.SRCALPHA)
            armor, dark, gold = (176, 42, 46), (96, 24, 30), (232, 186, 70)
            # Casque (kabuto) avec cornes dorées
            pygame.draw.rect(image, dark, (8, 2, 20, 12), border_radius=4)
            pygame.draw.polygon(image, gold, [(12, 4), (8, 0), (14, 3)])
            pygame.draw.polygon(image, gold, [(24, 4), (28, 0), (22, 3)])
            # Visage et masque
            pygame.draw.rect(image, (236, 196, 156), (12, 9, 14, 7))
            pygame.draw.rect(image, (20, 20, 20), (20, 11, 3, 2))
            pygame.draw.rect(image, dark, (12, 14, 14, 3))
            # Armure en plaques
            pygame.draw.rect(image, armor, (7, 17, 22, 15), border_radius=3)
            for y in (20, 24, 28):
                pygame.draw.line(image, dark, (8, y), (27, y), 1)
            pygame.draw.rect(image, dark, (4, 17, 6, 6), border_radius=2)   # épaulières
            pygame.draw.rect(image, dark, (26, 17, 6, 6), border_radius=2)
            # Katana tenu devant
            pygame.draw.line(image, (210, 214, 224), (28, 26), (35, 12), 2)
            pygame.draw.line(image, (60, 40, 30), (26, 29), (28, 26), 3)
            # Jambes (deux poses de marche)
            if step == 0:
                pygame.draw.rect(image, dark, (10, 32, 6, 12))
                pygame.draw.rect(image, dark, (20, 32, 6, 12))
            else:
                pygame.draw.rect(image, dark, (7, 32, 6, 12))
                pygame.draw.rect(image, dark, (23, 32, 6, 12))
            frames.append(image)
        return frames

    def update(self, dt: float, player) -> None:
        self._tick(dt)
        # Champ de vision : le ninja est devant le garde, à peu près à la même hauteur.
        dx = player.rect.centerx - self.rect.centerx
        dy = abs(player.rect.bottom - self.rect.bottom)
        self.alerted = dy < 50 and abs(dx) < self.VISION_RANGE and dx * self.facing > 0
        speed = self.speed * (1.9 if self.alerted else 1.0)

        self.position_x += self.facing * speed * dt
        if self.position_x <= self.x_min:
            self.position_x = float(self.x_min)
            self.facing = 1
        elif self.position_x + self.rect.width >= self.x_max:
            self.position_x = float(self.x_max - self.rect.width)
            self.facing = -1
        self.rect.x = round(self.position_x)
        self.frame_index = int(self.anim_time * (12 if self.alerted else 6)) % 2
        self._refresh_image()

    def draw_extra(self, surface: pygame.Surface, camera_x: int) -> None:
        if self.alerted:
            x, y = self.rect.centerx - camera_x, self.rect.top - 14
            pygame.draw.rect(surface, (255, 214, 70), (x - 2, y - 8, 5, 10))
            pygame.draw.rect(surface, (255, 214, 70), (x - 2, y + 4, 5, 4))


class FlyingEnemy(Enemy):
    """Corbeau : patrouille dans les airs en ondulant de haut en bas."""

    def __init__(self, x_min: int, x_max: int, center_y: int, speed: float, amplitude: float) -> None:
        super().__init__()
        self.rect.center = (x_min + self.rect.width // 2, center_y)
        self.position_x = float(self.rect.x)
        self.x_min = x_min
        self.x_max = x_max
        self.center_y = center_y
        self.speed = speed
        self.amplitude = amplitude

    def _build_frames(self) -> list[pygame.Surface]:
        frames = []
        for wings_up in (True, False):
            image = pygame.Surface((42, 30), pygame.SRCALPHA)
            black, purple = (26, 22, 34), (80, 64, 110)
            if wings_up:
                pygame.draw.polygon(image, black, [(14, 15), (2, 2), (24, 12)])
                pygame.draw.polygon(image, purple, [(14, 14), (6, 5), (20, 12)])
            else:
                pygame.draw.polygon(image, black, [(14, 15), (2, 28), (24, 18)])
                pygame.draw.polygon(image, purple, [(14, 17), (6, 25), (20, 18)])
            pygame.draw.ellipse(image, black, (8, 10, 24, 12))          # corps
            pygame.draw.circle(image, black, (32, 13), 6)               # tête
            pygame.draw.polygon(image, (240, 180, 60), [(37, 12), (42, 14), (37, 16)])  # bec
            pygame.draw.circle(image, (240, 60, 60), (33, 12), 2)       # œil rouge
            pygame.draw.polygon(image, black, [(9, 15), (0, 12), (0, 20)])  # queue
            frames.append(image)
        return frames

    def update(self, dt: float, player) -> None:
        self._tick(dt)
        self.position_x += self.facing * self.speed * dt
        if self.position_x <= self.x_min:
            self.position_x = float(self.x_min)
            self.facing = 1
        elif self.position_x + self.rect.width >= self.x_max:
            self.position_x = float(self.x_max - self.rect.width)
            self.facing = -1
        self.rect.x = round(self.position_x)
        self.rect.centery = round(self.center_y + math.sin(self.anim_time * 3) * self.amplitude)
        self.frame_index = int(self.anim_time * 8) % 2
        self._refresh_image()


class Archer(Enemy):
    """Archer immobile : se tourne vers le ninja et lui tire une flèche à intervalles réguliers."""

    RANGE = 480

    def __init__(self, center_x: int, bottom_y: int, projectiles: pygame.sprite.Group, fire_delay: float = 2.2) -> None:
        super().__init__()
        self.rect.midbottom = (center_x, bottom_y)
        self.projectiles = projectiles
        self.fire_delay = fire_delay
        self.fire_timer = fire_delay

    def _build_frames(self) -> list[pygame.Surface]:
        frames = []
        for drawn in (False, True):  # arc au repos / arc tendu
            image = pygame.Surface((36, 44), pygame.SRCALPHA)
            hood, dark = (46, 110, 64), (26, 64, 38)
            pygame.draw.polygon(image, hood, [(8, 16), (18, 0), (28, 16)])   # capuche
            pygame.draw.rect(image, (236, 196, 156), (13, 9, 11, 7))
            pygame.draw.rect(image, (20, 20, 20), (19, 11, 3, 2))
            pygame.draw.rect(image, hood, (9, 16, 18, 16), border_radius=3)
            pygame.draw.rect(image, (120, 80, 40), (9, 24, 18, 3))
            pygame.draw.rect(image, (140, 96, 50), (2, 14, 6, 16))             # carquois
            pygame.draw.rect(image, dark, (11, 32, 6, 12))
            pygame.draw.rect(image, dark, (19, 32, 6, 12))
            # Arc
            bow_x = 30 if drawn else 32
            pygame.draw.arc(image, (150, 100, 50), (bow_x - 8, 10, 12, 26), -1.4, 1.4, 3)
            string_x = 24 if drawn else bow_x
            pygame.draw.line(image, (230, 230, 230), (bow_x, 11), (string_x, 23), 1)
            pygame.draw.line(image, (230, 230, 230), (bow_x, 35), (string_x, 23), 1)
            frames.append(image)
        return frames

    def update(self, dt: float, player) -> None:
        self._tick(dt)
        dx = player.rect.centerx - self.rect.centerx
        self.facing = 1 if dx >= 0 else -1
        in_range = abs(dx) < self.RANGE and abs(player.rect.centery - self.rect.centery) < 280
        if in_range:
            self.fire_timer -= dt
            if self.fire_timer <= 0:
                self.fire_timer = self.fire_delay
                start_x = self.rect.right if self.facing > 0 else self.rect.left
                self.projectiles.add(Arrow((start_x, self.rect.top + 23), player.rect.center))
        else:
            self.fire_timer = max(self.fire_timer, 0.8)
        self.frame_index = 1 if in_range and self.fire_timer < 0.5 else 0
        self._refresh_image()


class Boss(Enemy):
    """Boss final (le Shogun) : beaucoup de vie, lance des boules de feu vers le ninja.

    Sous la moitié de sa vie, il devient enragé : plus rapide et tire 3 boules de feu.
    """

    points = BOSS_POINTS
    max_hp = 16
    name = "Le Shogun"
    ACTIVATION_RANGE = 620

    def __init__(
        self,
        x_min: int,
        x_max: int,
        bottom_y: int,
        projectiles: pygame.sprite.Group,
        hp: int = 16,
        speed_multiplier: float = 1.0,
        attack_multiplier: float = 1.0,
    ) -> None:
        super().__init__()
        self.max_hp = self.hp = hp          # dépend de la difficulté
        self.speed_multiplier = speed_multiplier
        self.attack_multiplier = attack_multiplier
        self.rect.bottomright = (x_max, bottom_y)
        self.position_x = float(self.rect.x)
        self.x_min = x_min
        self.x_max = x_max
        self.projectiles = projectiles
        self.walk_direction = -1
        self.attack_timer = 1.5
        self.active = False

    @property
    def enraged(self) -> bool:
        return self.hp <= self.max_hp // 2

    def _build_frames(self) -> list[pygame.Surface]:
        frames = []
        for step in range(2):
            image = pygame.Surface((72, 92), pygame.SRCALPHA)
            armor, dark, gold = (110, 30, 120), (52, 14, 60), (240, 190, 70)
            # Grandes cornes et casque
            pygame.draw.polygon(image, gold, [(20, 18), (6, 0), (26, 12)])
            pygame.draw.polygon(image, gold, [(52, 18), (66, 0), (46, 12)])
            pygame.draw.rect(image, dark, (18, 8, 36, 22), border_radius=8)
            # Masque de démon (oni) rouge
            pygame.draw.rect(image, (200, 40, 40), (24, 18, 28, 18), border_radius=4)
            pygame.draw.rect(image, (255, 230, 90), (38, 22, 6, 4))
            pygame.draw.rect(image, (255, 230, 90), (46, 22, 5, 4))
            pygame.draw.rect(image, (255, 255, 255), (32, 30, 18, 3))   # dents
            # Armure
            pygame.draw.rect(image, armor, (14, 36, 44, 34), border_radius=6)
            for y in (44, 52, 60):
                pygame.draw.line(image, dark, (16, y), (56, y), 2)
            pygame.draw.rect(image, dark, (6, 36, 14, 12), border_radius=4)
            pygame.draw.rect(image, dark, (52, 36, 14, 12), border_radius=4)
            pygame.draw.rect(image, gold, (14, 64, 44, 4))
            # Grand katana
            pygame.draw.line(image, (220, 224, 236), (58, 58), (71, 20), 4)
            pygame.draw.line(image, (70, 40, 30), (54, 66), (58, 58), 5)
            # Jambes
            offset = 4 if step else 0
            pygame.draw.rect(image, dark, (20 - offset, 70, 12, 22))
            pygame.draw.rect(image, dark, (40 + offset, 70, 12, 22))
            frames.append(image)
        return frames

    def update(self, dt: float, player) -> None:
        self._tick(dt)
        dx = player.rect.centerx - self.rect.centerx
        self.active = self.active or abs(dx) < self.ACTIVATION_RANGE
        if not self.active:
            self._refresh_image()
            return

        self.facing = 1 if dx >= 0 else -1
        speed = (150 if self.enraged else 85) * self.speed_multiplier
        self.position_x += self.walk_direction * speed * dt
        if self.position_x <= self.x_min:
            self.position_x = float(self.x_min)
            self.walk_direction = 1
        elif self.position_x + self.rect.width >= self.x_max:
            self.position_x = float(self.x_max - self.rect.width)
            self.walk_direction = -1
        self.rect.x = round(self.position_x)

        self.attack_timer -= dt
        if self.attack_timer <= 0:
            self.attack_timer = (1.4 if self.enraged else 2.1) * self.attack_multiplier
            mouth = (self.rect.centerx + 10 * self.facing, self.rect.top + 30)
            angles = (-14, 0, 14) if self.enraged else (0,)
            for angle in angles:
                self.projectiles.add(Fireball(mouth, player.rect.center, angle))

        self.frame_index = int(self.anim_time * 5) % 2
        self._refresh_image()
