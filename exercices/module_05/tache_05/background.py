"""Arrière-plans animés des niveaux, avec effet de parallaxe.

Chaque décor est composé de :
- un ciel en dégradé (avec la lune et des étoiles qui scintillent);
- des nuages qui dérivent lentement;
- trois couches (lointaine, moyenne, proche) qui défilent de moins en moins vite
  quand la caméra bouge : c'est ce qui donne l'impression de profondeur;
- des lumières animées (lanternes, torches) et des particules :
  pétales de cerisier (village), lucioles (forêt), braises (château).

Thèmes : « village » (village japonais de nuit), « forest » (forêt de bambous),
« castle » (château ennemi sous une lune rouge).
"""

import math
import random
from functools import lru_cache

import pygame

from settings import HEIGHT, WIDTH


# ----------------------------------------------------------------- utilitaires
def gradient(stops: list[tuple[float, tuple]]) -> pygame.Surface:
    """Dégradé vertical à plusieurs couleurs : stops = [(position 0..1, couleur), ...]."""
    surface = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0)
                color = [round(a + (b - a) * k) for a, b in zip(c0, c1)]
                break
        pygame.draw.line(surface, color, (0, y), (WIDTH, y))
    return surface


def wave_height(x: float, base: int, waves: list[tuple[float, int, float]]) -> float:
    """Crête faite de sinus dont la période divise WIDTH : la couche se répète sans couture."""
    return base + sum(amp * math.sin(2 * math.pi * x * k / WIDTH + phase) for amp, k, phase in waves)


def ridge(layer: pygame.Surface, color: tuple, base: int, waves: list) -> None:
    points = [(0, HEIGHT)] + [(x, wave_height(x, base, waves)) for x in range(0, WIDTH + 1, 6)] + [(WIDTH, HEIGHT)]
    pygame.draw.polygon(layer, color, points)


@lru_cache(maxsize=512)
def soft_circle(radius: int, color: tuple, alpha: int) -> pygame.Surface:
    """Halo lumineux : cercles transparents empilés, plus intense au centre.

    Le résultat est gardé en mémoire (lru_cache) : chaque halo n'est dessiné qu'une fois.
    """
    surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -max(1, radius // 8)):
        ring = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(ring, (*color, alpha), (radius, radius), r)
        surface.blit(ring, (0, 0))
    return surface


def wrapped_x(x: float, offset: float, margin: int = 60) -> list[float]:
    """Positions à l'écran d'un point d'une couche qui se répète tous les WIDTH pixels."""
    base = (x - offset) % WIDTH
    return [sx for sx in (base - WIDTH, base, base + WIDTH) if -margin < sx < WIDTH + margin]


class Background:
    """Décor animé d'un niveau (ou du menu)."""

    def __init__(self, theme: str) -> None:
        self.theme = theme
        self.rng = random.Random(theme)  # même décor à chaque partie
        self.time = 0.0
        self.layers: list[tuple[pygame.Surface, float]] = []   # (image, vitesse de parallaxe)
        self.lights: list[dict] = []                            # lanternes et torches animées
        self.stars: list[tuple[int, int, float, int]] = []
        self.clouds: list[dict] = []
        self.particles: list[dict] = []
        self.flash = 0.0           # éclair (château)
        self.next_flash = 6.0
        {"village": self._village, "forest": self._forest, "castle": self._castle}[theme]()

    # --------------------------------------------------------------- éléments
    def _add_stars(self, count: int, max_y: int, avoid: tuple[int, int, int]) -> None:
        ax, ay, ar = avoid
        while len(self.stars) < count:
            x, y = self.rng.randrange(WIDTH), self.rng.randrange(max_y)
            if math.hypot(x - ax, y - ay) > ar:
                self.stars.append((x, y, self.rng.uniform(0, 6.28), self.rng.randint(140, 255)))

    def _moon(self, sky: pygame.Surface, center: tuple[int, int], radius: int, color: tuple, glow: tuple) -> None:
        halo = soft_circle(radius * 3, glow, 9)
        sky.blit(halo, (center[0] - radius * 3, center[1] - radius * 3))
        pygame.draw.circle(sky, color, center, radius)
        shade = [max(0, c - 22) for c in color]
        for dx, dy, r in ((-14, -8, 9), (12, 10, 6), (-4, 16, 5), (16, -14, 4)):  # cratères
            pygame.draw.circle(sky, shade, (center[0] + dx, center[1] + dy), r)

    def _add_clouds(self, count: int, color: tuple, alpha: int, y_range: tuple[int, int]) -> None:
        for _ in range(count):
            w = self.rng.randint(160, 300)
            surface = pygame.Surface((w, 70), pygame.SRCALPHA)
            for _ in range(7):
                puff = pygame.Surface((w, 70), pygame.SRCALPHA)
                pw, ph = self.rng.randint(w // 3, w // 2), self.rng.randint(22, 40)
                px, py = self.rng.randint(0, w - pw), self.rng.randint(10, 70 - ph)
                pygame.draw.ellipse(puff, (*color, alpha), (px, py, pw, ph))
                surface.blit(puff, (0, 0))
            self.clouds.append({
                "image": surface,
                "x": self.rng.uniform(0, WIDTH + 300),
                "y": self.rng.randint(*y_range),
                "speed": self.rng.uniform(6, 16),
            })

    def _bamboo(self, layer: pygame.Surface, x: int, width: int, color: tuple, leaves: bool) -> None:
        dark = [max(0, c - 14) for c in color]
        light = [min(255, c + 14) for c in color]
        start = self.rng.randint(0, 60)
        for dx in (0, -WIDTH, WIDTH):  # dessin répété pour que la couche se raccorde
            bx = x + dx
            pygame.draw.rect(layer, color, (bx, 0, width, HEIGHT))
            pygame.draw.rect(layer, light, (bx + 2, 0, max(1, width // 5), HEIGHT))   # reflet
            for y in range(start, HEIGHT, 70):
                pygame.draw.line(layer, dark, (bx - 1, y), (bx + width, y), 3)          # nœuds
                if leaves and y < 420:
                    side = 1 if (y // 70) % 2 else -1
                    root = bx + width if side > 0 else bx
                    tip = (root + side * 38, y - 14)
                    pygame.draw.polygon(layer, color, [(root, y), tip, (root + side * 10, y + 6)])

    def _sakura_tree(self, layer: pygame.Surface, x: int, base_y: int, scale: float) -> None:
        trunk = (34, 20, 34)
        pygame.draw.polygon(layer, trunk, [(x - 7 * scale, base_y), (x - 3 * scale, base_y - 110 * scale),
                                           (x + 4 * scale, base_y - 110 * scale), (x + 8 * scale, base_y)])
        pygame.draw.line(layer, trunk, (x, base_y - 80 * scale), (x - 45 * scale, base_y - 135 * scale), max(2, int(5 * scale)))
        pygame.draw.line(layer, trunk, (x, base_y - 95 * scale), (x + 50 * scale, base_y - 140 * scale), max(2, int(5 * scale)))
        for _ in range(26):  # feuillage de fleurs roses
            cx = x + self.rng.uniform(-75, 75) * scale
            cy = base_y - self.rng.uniform(105, 175) * scale
            r = int(self.rng.uniform(14, 26) * scale)
            color = self.rng.choice([(196, 100, 146), (222, 132, 172), (170, 80, 128)])
            blossom = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(blossom, (*color, 215), (r, r), r)
            layer.blit(blossom, (cx - r, cy - r))

    # ------------------------------------------------------------------ thèmes
    def _village(self) -> None:
        sky = gradient([(0, (8, 10, 36)), (0.55, (58, 36, 92)), (1, (156, 84, 112))])
        self._moon(sky, (620, 105), 44, (248, 238, 206), (255, 236, 200))
        self._add_stars(130, 330, (620, 105, 90))
        self.sky = sky
        self._add_clouds(5, (190, 170, 220), 26, (60, 220))

        # Couche lointaine : chaîne de montagnes et mont Fuji enneigé
        far = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ridge(far, (58, 44, 96), 350, [(40, 1, 0.0), (18, 3, 1.0)])
        pygame.draw.polygon(far, (70, 52, 112), [(170, 390), (330, 205), (490, 390)])
        pygame.draw.polygon(far, (232, 228, 244), [(292, 249), (330, 205), (368, 249), (350, 242), (338, 254),
                                                   (322, 244), (308, 256)])
        ridge(far, (44, 34, 78), 410, [(22, 2, 2.0), (12, 5, 0.3)])

        # Couche moyenne : pagode, torii et maisons aux fenêtres éclairées
        mid = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        house = (26, 20, 46)
        px = 120
        for w, y in ((120, 360), (100, 318), (80, 280), (62, 246)):  # pagode à 4 toits
            pygame.draw.rect(mid, house, (px - w // 2 + 14, y, w - 28, 46))
            pygame.draw.polygon(mid, house, [(px - w // 2 - 14, y + 8), (px - w // 2, y - 4), (px, y - 20),
                                             (px + w // 2, y - 4), (px + w // 2 + 14, y + 8)])
            pygame.draw.rect(mid, (236, 170, 80), (px - 6, y + 16, 12, 16))
        pygame.draw.line(mid, house, (px, 228), (px, 196), 3)
        for x in range(250, WIDTH - 60, 180):
            w, h = 130, self.rng.randint(80, 120)
            top = 530 - h
            pygame.draw.rect(mid, house, (x, top, w, h))
            pygame.draw.polygon(mid, house, [(x - 20, top + 6), (x + 10, top - 22), (x + w - 10, top - 22),
                                             (x + w + 20, top + 6)])
            for wx in range(x + 14, x + w - 24, 36):
                pygame.draw.rect(mid, (242, 186, 96), (wx, top + 28, 18, 22))
                pygame.draw.line(mid, house, (wx + 9, top + 28), (wx + 9, top + 50), 2)
                pygame.draw.line(mid, house, (wx, top + 39), (wx + 18, top + 39), 2)
        # Torii (portail rouge)
        tx = 690
        red = (120, 30, 40)
        pygame.draw.rect(mid, red, (tx, 400, 10, 130))
        pygame.draw.rect(mid, red, (tx + 70, 400, 10, 130))
        pygame.draw.polygon(mid, red, [(tx - 20, 392), (tx + 100, 392), (tx + 108, 380), (tx - 28, 380)])
        pygame.draw.rect(mid, red, (tx - 6, 412, 92, 8))

        # Couche proche : cerisiers en fleurs et guirlande de lanternes
        near = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for x, scale in ((90, 1.15), (470, 0.95)):
            self._sakura_tree(near, x, 560, scale)
        for i in range(9):  # guirlande entre les arbres
            lx = 150 + i * 36
            ly = 300 + int(18 * math.sin(i / 8 * math.pi))
            pygame.draw.line(near, (40, 30, 40), (lx, ly - 6), (lx + 36, 300 + int(18 * math.sin((i + 1) / 8 * math.pi)) - 6), 1)
            self.lights.append({"x": lx, "y": ly, "factor": 0.6, "kind": "lantern",
                                "color": (255, 120, 80) if i % 2 else (255, 190, 90), "phase": i})

        self.layers = [(far, 0.12), (mid, 0.3), (near, 0.55)]
        for _ in range(45):  # pétales de cerisier qui tombent
            self.particles.append(self._new_particle(random_y=True))

    def _forest(self) -> None:
        sky = gradient([(0, (4, 18, 20)), (0.5, (22, 58, 48)), (1, (70, 116, 86))])
        self._moon(sky, (170, 90), 32, (220, 238, 210), (200, 240, 210))
        # Rayons de lune qui traversent la forêt
        for i, angle in enumerate((-0.25, -0.05, 0.18, 0.38)):
            ray = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            x2 = 170 + math.tan(angle) * 600
            pygame.draw.polygon(ray, (210, 240, 210, 14), [(150, 90), (190, 90), (x2 + 90 + i * 20, HEIGHT), (x2 - 40, HEIGHT)])
            sky.blit(ray, (0, 0))
        self._add_stars(40, 220, (170, 90, 70))
        self.sky = sky
        self._add_clouds(4, (170, 210, 190), 18, (40, 160))

        far = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ridge(far, (34, 74, 58), 360, [(26, 2, 0.5), (12, 5, 2.0)])
        for _ in range(32):
            self._bamboo(far, self.rng.randrange(WIDTH), 7, (52, 96, 74), leaves=False)
        mist = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(300, HEIGHT, 3):
            pygame.draw.line(mist, (150, 200, 175, min(70, (y - 300) // 3)), (0, y), (WIDTH, y), 3)
        far.blit(mist, (0, 0))

        mid = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for _ in range(16):
            self._bamboo(mid, self.rng.randrange(WIDTH), 11, (30, 66, 48), leaves=True)
        fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(380, HEIGHT, 3):
            pygame.draw.line(fog, (160, 210, 185, min(50, (y - 380) // 3)), (0, y), (WIDTH, y), 3)
        mid.blit(fog, (0, 0))

        near = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for _ in range(7):
            self._bamboo(near, self.rng.randrange(WIDTH), 17, (14, 36, 26), leaves=True)
        # Fougères au pied des bambous
        for x in range(0, WIDTH, 26):
            for side in (-1, 1):
                pygame.draw.polygon(near, (18, 48, 30), [(x, 535), (x + side * 22, 500 + (x * 7) % 18), (x + side * 6, 535)])
        # Lanternes de pierre (tōrō) avec une petite flamme
        for x in (230, 620):
            stone = (60, 70, 64)
            pygame.draw.rect(near, stone, (x - 6, 490, 12, 40))
            pygame.draw.rect(near, stone, (x - 16, 470, 32, 22))
            pygame.draw.polygon(near, stone, [(x - 24, 472), (x, 455), (x + 24, 472)])
            pygame.draw.rect(near, (18, 22, 20), (x - 8, 475, 16, 12))
            self.lights.append({"x": x, "y": 481, "factor": 0.55, "kind": "flame", "color": (255, 190, 90), "phase": x})

        self.layers = [(far, 0.12), (mid, 0.3), (near, 0.55)]
        for _ in range(35):  # lucioles
            self.particles.append(self._new_particle(random_y=True))

    def _castle(self) -> None:
        sky = gradient([(0, (20, 2, 10)), (0.5, (86, 20, 30)), (1, (178, 70, 44))])
        self._moon(sky, (640, 115), 50, (236, 96, 80), (255, 90, 70))
        self._add_stars(60, 260, (640, 115, 100))
        self.sky = sky
        self._add_clouds(6, (60, 14, 24), 70, (40, 240))

        far = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ridge(far, (60, 16, 28), 380, [(30, 1, 1.0), (14, 4, 0.0)])
        # Donjon japonais (tenshu) à plusieurs toits
        keep, x = (44, 10, 22), 330
        pygame.draw.polygon(far, keep, [(x - 110, 400), (x - 90, 330), (x + 90, 330), (x + 110, 400)])  # base
        for w, y in ((170, 300), (140, 254), (110, 212), (80, 174)):
            pygame.draw.rect(far, keep, (x - w // 2 + 14, y, w - 28, 44))
            pygame.draw.polygon(far, keep, [(x - w // 2 - 16, y + 10), (x - w // 2 + 4, y - 6), (x, y - 22),
                                            (x + w // 2 - 4, y - 6), (x + w // 2 + 16, y + 10)])
            for wx in range(x - w // 2 + 26, x + w // 2 - 26, 22):
                pygame.draw.rect(far, (240, 150, 70), (wx, y + 18, 8, 12))
        pygame.draw.polygon(far, (230, 180, 70), [(x - 12, 152), (x - 20, 136), (x - 6, 148)])       # shachihoko
        pygame.draw.polygon(far, (230, 180, 70), [(x + 12, 152), (x + 20, 136), (x + 6, 148)])

        mid = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        wall = (54, 18, 30)
        pygame.draw.rect(mid, wall, (0, 380, WIDTH, HEIGHT - 380))
        for x in range(0, WIDTH, 40):  # créneaux
            pygame.draw.rect(mid, wall, (x, 362, 24, 18))
        for row, y in enumerate(range(392, HEIGHT, 22)):  # pierres du mur
            pygame.draw.line(mid, (42, 12, 22), (0, y), (WIDTH, y), 2)
            for bx in range((row % 2) * 30, WIDTH, 60):
                pygame.draw.line(mid, (42, 12, 22), (bx, y), (bx + 0, y + 22), 2)
        for tx in (90, 540):  # tours de garde
            pygame.draw.rect(mid, wall, (tx, 280, 90, 110))
            pygame.draw.polygon(mid, wall, [(tx - 20, 286), (tx + 45, 240), (tx + 110, 286)])
            pygame.draw.rect(mid, (240, 140, 60), (tx + 36, 310, 18, 24))

        near = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        stone = (32, 18, 28)
        for x in range(60, WIDTH, 265):
            pygame.draw.rect(near, stone, (x, 130, 52, 410))                        # pilier
            pygame.draw.rect(near, (48, 26, 40), (x - 6, 124, 64, 14))
            pygame.draw.rect(near, (48, 26, 40), (x + 8, 130, 6, 410))
            pygame.draw.rect(near, (150, 26, 40), (x + 66, 150, 42, 130))            # bannière
            pygame.draw.polygon(near, (150, 26, 40), [(x + 66, 280), (x + 87, 300), (x + 108, 280)])
            pygame.draw.rect(near, (100, 16, 28), (x + 66, 150, 42, 6))
            pygame.draw.circle(near, (232, 190, 80), (x + 87, 200), 11, 3)
            pygame.draw.circle(near, (232, 190, 80), (x + 87, 200), 4)
            pygame.draw.rect(near, (70, 50, 40), (x + 20, 252, 12, 20))              # support de torche
            self.lights.append({"x": x + 26, "y": 244, "factor": 0.55, "kind": "flame", "color": (255, 150, 60), "phase": x})
        # Chaînes qui pendent
        for x in (200, 470, 735):
            for y in range(0, 120, 10):
                pygame.draw.ellipse(near, (40, 30, 36), (x - 3, y, 6, 11), 2)

        self.layers = [(far, 0.12), (mid, 0.3), (near, 0.55)]
        for _ in range(40):  # braises qui montent
            self.particles.append(self._new_particle(random_y=True))

    # -------------------------------------------------------------- particules
    def _new_particle(self, random_y: bool = False) -> dict:
        rng = random
        if self.theme == "village":   # pétale : tombe en se balançant
            return {"x": rng.uniform(0, WIDTH), "y": rng.uniform(-20, HEIGHT) if random_y else -10,
                    "vy": rng.uniform(25, 55), "phase": rng.uniform(0, 6.28), "size": rng.randint(3, 6)}
        if self.theme == "forest":    # luciole : flotte et clignote
            return {"x": rng.uniform(0, WIDTH), "y": rng.uniform(150, 520), "phase": rng.uniform(0, 6.28),
                    "speed": rng.uniform(0.4, 1.0), "size": rng.randint(2, 3)}
        # braise : monte et s'éteint
        return {"x": rng.uniform(0, WIDTH), "y": rng.uniform(200, HEIGHT) if random_y else HEIGHT + 5,
                "vy": rng.uniform(-70, -30), "phase": rng.uniform(0, 6.28), "life": rng.uniform(2, 5),
                "size": rng.randint(2, 4)}

    def update(self, dt: float) -> None:
        self.time += dt
        for cloud in self.clouds:
            cloud["x"] -= cloud["speed"] * dt
            if cloud["x"] < -cloud["image"].get_width():
                cloud["x"] += WIDTH + cloud["image"].get_width() + 100

        for i, p in enumerate(self.particles):
            if self.theme == "village":
                p["y"] += p["vy"] * dt
                p["x"] += math.sin(self.time * 1.5 + p["phase"]) * 30 * dt - 12 * dt
                if p["y"] > HEIGHT:
                    self.particles[i] = self._new_particle()
            elif self.theme == "forest":
                p["x"] += math.cos(self.time * p["speed"] + p["phase"]) * 18 * dt
                p["y"] += math.sin(self.time * p["speed"] * 1.3 + p["phase"]) * 14 * dt
            else:
                p["y"] += p["vy"] * dt
                p["x"] += math.sin(self.time * 2 + p["phase"]) * 15 * dt
                p["life"] -= dt
                if p["life"] <= 0 or p["y"] < 0:
                    self.particles[i] = self._new_particle()

        if self.theme == "castle":  # éclair de temps en temps
            self.flash = max(0.0, self.flash - dt)
            self.next_flash -= dt
            if self.next_flash <= 0:
                self.flash = 0.25
                self.next_flash = random.uniform(9, 16)

    # -------------------------------------------------------------- affichage
    @staticmethod
    def _blit_repeating(surface: pygame.Surface, layer: pygame.Surface, offset: float) -> None:
        x = -round(offset) % WIDTH
        surface.blit(layer, (x - WIDTH, 0))
        surface.blit(layer, (x, 0))

    def _draw_lights(self, surface: pygame.Surface, camera_x: int) -> None:
        for light in self.lights:
            flicker = 0.85 + 0.15 * math.sin(self.time * 9 + light["phase"]) + random.uniform(-0.05, 0.05)
            for sx in wrapped_x(light["x"], camera_x * light["factor"]):
                y = light["y"]
                glow_radius = int(26 * flicker)
                glow = soft_circle(glow_radius, light["color"], 10)
                surface.blit(glow, (sx - glow_radius, y - glow_radius))
                if light["kind"] == "lantern":  # lanterne en papier
                    pygame.draw.ellipse(surface, light["color"], (sx - 7, y - 9, 14, 18))
                    pygame.draw.line(surface, (90, 30, 20), (sx - 7, y), (sx + 7, y), 1)
                    pygame.draw.rect(surface, (40, 24, 20), (sx - 3, y - 11, 6, 3))
                else:                           # flamme
                    h = int(16 * flicker)
                    pygame.draw.polygon(surface, light["color"], [(sx - 6, y + 6), (sx, y - h), (sx + 6, y + 6)])
                    pygame.draw.polygon(surface, (255, 236, 150), [(sx - 3, y + 6), (sx, y - h // 2), (sx + 3, y + 6)])

    def _draw_particles(self, surface: pygame.Surface, camera_x: int) -> None:
        for p in self.particles:
            for sx in wrapped_x(p["x"], camera_x * 0.7, 10):
                y = p["y"]
                if self.theme == "village":
                    w = p["size"] * (0.6 + 0.4 * abs(math.sin(self.time * 3 + p["phase"])))  # le pétale tourne
                    pygame.draw.ellipse(surface, (246, 178, 206), (sx, y, max(2, w), p["size"]))
                elif self.theme == "forest":
                    brightness = 0.5 + 0.5 * math.sin(self.time * 3 + p["phase"])
                    if brightness > 0.25:
                        glow = soft_circle(7, (200, 255, 120), int(26 * brightness) // 2 * 2)
                        surface.blit(glow, (sx - 7, y - 7))
                        pygame.draw.circle(surface, (230, 255, 160), (round(sx), round(y)), p["size"] - 1)
                else:
                    heat = max(0.0, min(1.0, p["life"] / 3))
                    color = (255, int(120 + 100 * heat), 60)
                    pygame.draw.rect(surface, color, (sx, y, p["size"], p["size"]))

    def draw(self, surface: pygame.Surface, camera_x: int) -> None:
        surface.blit(self.sky, (0, 0))
        for x, y, phase, brightness in self.stars:  # étoiles qui scintillent
            b = int(brightness * (0.55 + 0.45 * math.sin(self.time * 2.5 + phase)))
            surface.fill((b, b, b), (x, y, 2 if brightness > 230 else 1, 2 if brightness > 230 else 1))
        for cloud in self.clouds:
            for sx in wrapped_x(cloud["x"] - camera_x * 0.05, 0, cloud["image"].get_width()):
                surface.blit(cloud["image"], (sx, cloud["y"]))
        for layer, factor in self.layers:
            self._blit_repeating(surface, layer, camera_x * factor)
        self._draw_lights(surface, camera_x)
        self._draw_particles(surface, camera_x)
        if self.flash > 0:
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 220, 220, int(160 * self.flash)))
            surface.blit(flash, (0, 0))
