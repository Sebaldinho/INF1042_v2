"""Objets à récupérer (parchemin, pièce, cœur, énergie, power-ups), porte de sortie et lanternes.

Tous les objets héritent de Collectible, qui les fait flotter doucement et
définit la méthode `apply()` appelée quand le ninja les touche (polymorphisme).
"""

import math

import pygame

from settings import COIN_POINTS, ENERGY_COLOR, HEART_COLOR, POWERUP_COLORS, SCROLL_POINTS


class Collectible(pygame.sprite.Sprite):
    """Objet qui flotte; `apply(player)` renvoie les points gagnés."""

    points = 0
    label = ""  # texte affiché quand l'objet est ramassé
    sound = ""  # nom du son joué (voir sound.py)

    def __init__(self, center: tuple[int, int], lifetime: float | None = None) -> None:
        super().__init__()
        self.base_image = self._build_image()
        self.image = self.base_image
        self.rect = self.image.get_rect(center=center)
        self.base_y = center[1]
        self.time = center[0] / 100  # décalage : les objets ne bougent pas tous ensemble
        self.lifetime = lifetime     # None = reste pour toujours (duel : disparaît après un moment)

    def _build_image(self) -> pygame.Surface:
        raise NotImplementedError

    def update(self, dt: float) -> None:
        self.time += dt
        self.rect.centery = round(self.base_y + math.sin(self.time * 4) * 3)
        if self.lifetime is not None:
            self.lifetime -= dt
            if self.lifetime <= 0:
                self.kill()
            elif self.lifetime < 3:  # clignote avant de disparaître
                self.image = self.base_image if int(self.lifetime * 8) % 2 else pygame.Surface((1, 1), pygame.SRCALPHA)
            else:
                self.image = self.base_image

    def apply(self, player) -> int:
        return self.points


class Scroll(Collectible):
    """Parchemin secret : objectif principal, ouvre la sortie quand tous sont pris."""

    points = SCROLL_POINTS
    label = f"+{SCROLL_POINTS}"
    sound = "scroll"

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((30, 22), pygame.SRCALPHA)
        pygame.draw.rect(image, (240, 226, 186), (5, 3, 20, 16))                # papier
        for y in (7, 11, 15):
            pygame.draw.line(image, (150, 110, 80), (8, y), (21, y), 1)        # écriture
        pygame.draw.rect(image, (160, 40, 40), (0, 1, 6, 20), border_radius=3)  # rouleaux
        pygame.draw.rect(image, (160, 40, 40), (24, 1, 6, 20), border_radius=3)
        pygame.draw.circle(image, (230, 60, 60), (15, 11), 3)                   # sceau
        return image


class Coin(Collectible):
    """Pièce d'or (mon japonais troué) : points en bonus."""

    points = COIN_POINTS
    label = f"+{COIN_POINTS}"
    sound = "coin"

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(image, (255, 196, 60), (10, 10), 9)
        pygame.draw.circle(image, (255, 236, 150), (10, 10), 9, 2)
        pygame.draw.rect(image, (120, 80, 20), (7, 7, 6, 6))  # trou carré
        return image


class Heart(Collectible):
    """Cœur : redonne une vie."""

    label = "+1 vie"
    sound = "heart"

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((24, 22), pygame.SRCALPHA)
        pygame.draw.circle(image, HEART_COLOR, (7, 7), 6)
        pygame.draw.circle(image, HEART_COLOR, (17, 7), 6)
        pygame.draw.polygon(image, HEART_COLOR, [(1, 9), (23, 9), (12, 21)])
        pygame.draw.circle(image, (255, 190, 200), (6, 5), 2)
        return image

    def apply(self, player) -> int:
        player.gain_life()
        return 0


class Energy(Collectible):
    """Orbe d'énergie : lancer de shurikens beaucoup plus rapide pendant quelques secondes."""

    label = "Énergie !"
    sound = "energy"

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(image, (*ENERGY_COLOR, 90), (12, 12), 12)
        pygame.draw.circle(image, ENERGY_COLOR, (12, 12), 8)
        pygame.draw.polygon(image, (255, 255, 255), [(13, 4), (8, 13), (12, 13), (10, 20), (16, 10), (12, 10)])
        return image

    def apply(self, player) -> int:
        player.gain_energy()
        return 0


class PowerUp(Collectible):
    """Classe de base des power-ups : donne un bonus temporaire au ninja qui le touche."""

    kind = ""
    sound = "powerup"

    def _build_image(self) -> pygame.Surface:
        color = POWERUP_COLORS[self.kind]
        image = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(image, (*color, 70), (15, 15), 15)      # halo
        pygame.draw.circle(image, (24, 22, 38), (15, 15), 11)      # médaillon sombre
        pygame.draw.circle(image, color, (15, 15), 11, 2)
        self._draw_symbol(image, color)
        return image

    def _draw_symbol(self, image: pygame.Surface, color: tuple) -> None:
        raise NotImplementedError

    def apply(self, player) -> int:
        player.add_buff(self.kind)
        return 0


class SpeedBoost(PowerUp):
    """Sandale ailée : le ninja court 45 % plus vite pendant 8 s."""

    kind = "speed"
    label = "Vitesse !"

    def _draw_symbol(self, image, color):
        pygame.draw.polygon(image, color, [(9, 19), (15, 19), (19, 15), (21, 19), (21, 21), (9, 21)])
        pygame.draw.polygon(image, (255, 255, 255), [(15, 13), (22, 8), (20, 13), (24, 11), (19, 17)])


class Shield(PowerUp):
    """Bouclier : absorbe le prochain coup (dure 12 s)."""

    kind = "shield"
    label = "Bouclier !"

    def _draw_symbol(self, image, color):
        pygame.draw.polygon(image, color, [(15, 8), (21, 10), (20, 17), (15, 22), (10, 17), (9, 10)])
        pygame.draw.line(image, (255, 255, 255), (15, 10), (15, 20), 2)


class Rage(PowerUp):
    """Rage : les dégâts du ninja sont doublés pendant 8 s."""

    kind = "rage"
    label = "Force x2 !"

    def _draw_symbol(self, image, color):
        pygame.draw.polygon(image, color, [(15, 7), (19, 13), (18, 10), (22, 16), (19, 22), (11, 22),
                                           (8, 16), (12, 10), (12, 14)])
        pygame.draw.polygon(image, (255, 230, 150), [(15, 13), (18, 18), (15, 21), (12, 18)])


class TripleShot(PowerUp):
    """Triple shuriken : chaque lancer envoie trois étoiles en éventail pendant 8 s."""

    kind = "triple"
    label = "Triple shuriken !"

    def _draw_symbol(self, image, color):
        for cx, cy in ((10, 18), (15, 10), (20, 18)):
            points = []
            for i in range(8):
                radius = 4 if i % 2 == 0 else 1.5
                angle = i * math.pi / 4
                points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
            pygame.draw.polygon(image, color, points)


POWERUP_TYPES = {cls.kind: cls for cls in (SpeedBoost, Shield, Rage, TripleShot)}


class Door(pygame.sprite.Sprite):
    """Porte de sortie (porte coulissante japonaise) : verrouillée au départ."""

    WIDTH = 50
    HEIGHT = 72

    def __init__(self, midbottom: tuple[int, int]) -> None:
        super().__init__()
        self.locked = True
        self.image = self._build_image()
        self.rect = self.image.get_rect(midbottom=midbottom)

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        wood = (110, 60, 36)
        pygame.draw.rect(image, wood, (0, 0, self.WIDTH, self.HEIGHT))          # cadre
        pygame.draw.rect(image, (40, 20, 14), (0, 0, self.WIDTH, 8))            # linteau
        paper = (90, 90, 100) if self.locked else (255, 236, 170)               # lumière si ouverte
        pygame.draw.rect(image, paper, (5, 10, self.WIDTH - 10, self.HEIGHT - 12))
        for x in (17, 33):
            pygame.draw.line(image, wood, (x, 10), (x, self.HEIGHT), 2)
        for y in (28, 46):
            pygame.draw.line(image, wood, (5, y), (self.WIDTH - 5, y), 2)
        if self.locked:  # cadenas
            pygame.draw.rect(image, (210, 170, 60), (18, 38, 14, 12), border_radius=2)
            pygame.draw.circle(image, (210, 170, 60), (25, 38), 5, 2)
        return image

    def unlock(self) -> None:
        self.locked = False
        self.image = self._build_image()


class Lantern(pygame.sprite.Sprite):
    """Point de contrôle : la lanterne s'allume quand le ninja passe devant.

    Après une chute, le ninja réapparaît à la dernière lanterne allumée.
    """

    def __init__(self, x: int, bottom_y: int) -> None:
        super().__init__()
        self.lit = False
        self.image = self._build_image()
        self.rect = self.image.get_rect(midbottom=(x, bottom_y))

    def _build_image(self) -> pygame.Surface:
        image = pygame.Surface((22, 60), pygame.SRCALPHA)
        pygame.draw.rect(image, (60, 50, 44), (9, 20, 4, 40))   # poteau
        color = (255, 170, 60) if self.lit else (110, 70, 60)
        if self.lit:
            pygame.draw.circle(image, (255, 200, 90, 80), (11, 12), 11)
        pygame.draw.ellipse(image, color, (3, 2, 16, 20))
        pygame.draw.line(image, (60, 30, 20), (3, 12), (19, 12), 1)
        return image

    def light(self) -> bool:
        """Allume la lanterne; renvoie True si elle vient de s'allumer."""
        if self.lit:
            return False
        self.lit = True
        self.image = self._build_image()
        return True
