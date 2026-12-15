"""Un niveau : construit les sprites à partir des données, gère la caméra et les collisions.

Pendant chaque image, le niveau note ce qui s'est passé dans `events` (ex. "scroll",
"hurt", "deflect"); la classe Game s'en sert pour jouer les sons.
"""

import random

import pygame

from background import Background
from collectible import POWERUP_TYPES, Coin, Door, Energy, Heart, Lantern, Scroll
from effects import FloatingText, burst, dash_dust
from enemy import Archer, Boss, FlyingEnemy, SamuraiGuard
from platforms import PLATFORM_HEIGHT, MovingPlatform, Platform, Spikes
from player import Player
from weapon import SwordSlash
from settings import (
    ACCENT_COLOR,
    DANGER_COLOR,
    DIFFICULTIES,
    ENERGY_COLOR,
    GROUND_HEIGHT,
    GROUND_Y,
    HEIGHT,
    SUCCESS_COLOR,
    WIDTH,
)


def merge_difficulty(data: dict, difficulty: str) -> dict:
    """Renvoie une copie des données du niveau avec les ajouts de la difficulté choisie.

    « difficile » reçoit les ajouts de « moyen » et les siens.
    """
    merged = {key: (list(value) if isinstance(value, list) else value) for key, value in data.items()}
    extras = data.get("extras", {})
    steps = ["moyen", "difficile"] if difficulty == "difficile" else [difficulty]
    for step in steps:
        for key, values in extras.get(step, {}).items():
            merged[key] = merged[key] + list(values)
    return merged


class Level:
    def __init__(self, number: int, data: dict, difficulty: str = "moyen") -> None:
        mode = DIFFICULTIES[difficulty]
        data = merge_difficulty(data, difficulty)
        self.number = number
        self.name = data["name"]
        self.difficulty = data["difficulty"]
        self.width = data["width"]
        self.player_start = data["player_start"]
        self.respawn_point = self.player_start
        self.background = Background(data["theme"])
        theme = data["theme"]

        # Plateformes (le sol compte comme une plateforme)
        self.platforms = pygame.sprite.Group()
        for x, w in data["ground"]:
            self.platforms.add(Platform((x, GROUND_Y, w, GROUND_HEIGHT), theme, is_ground=True))
        for x, y, w in data["platforms"]:
            self.platforms.add(Platform((x, y, w, PLATFORM_HEIGHT), theme))
        for x, y, w, low, high, speed, axis in data["moving_platforms"]:
            speed *= mode["platform_speed"]
            self.platforms.add(MovingPlatform(x, y, w, low, high, speed, axis, style=theme))
        self.spikes = pygame.sprite.Group(*(Spikes(*values) for values in data["spikes"]))

        # Ennemis (les archers et le boss ajoutent leurs tirs dans enemy_projectiles)
        self.shurikens = pygame.sprite.Group()
        self.enemy_projectiles = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        speed_factor = mode["enemy_speed"]
        for x_min, x_max, bottom, speed in data["guards"]:
            self.enemies.add(SamuraiGuard(x_min, x_max, bottom, speed * speed_factor))
        for x_min, x_max, center_y, speed, amplitude in data["flyers"]:
            self.enemies.add(FlyingEnemy(x_min, x_max, center_y, speed * speed_factor, amplitude))
        for x, bottom, delay in data["archers"]:
            self.enemies.add(Archer(x, bottom, self.enemy_projectiles, delay * mode["archer_delay"]))
        self.boss = None
        if data["boss"] is not None:
            x_min, x_max = data["boss"]
            self.boss = Boss(x_min, x_max, GROUND_Y, self.enemy_projectiles,
                             mode["boss_hp"], speed_factor, mode["boss_attack"])
            self.enemies.add(self.boss)

        # Objets
        self.scrolls = pygame.sprite.Group(*(Scroll(c) for c in data["scrolls"]))
        self.total_scrolls = len(self.scrolls)
        self.items = pygame.sprite.Group(
            *(Coin(c) for c in data["coins"]),
            *(Heart(c) for c in data["hearts"]),
            *(Energy(c) for c in data["energy"]),
            *(POWERUP_TYPES[kind](c) for kind, c in data.get("powerups", [])),
        )
        self.lanterns = pygame.sprite.Group(*(Lantern(x, GROUND_Y) for x in data["lanterns"]))
        self.door = Door((data["door"], GROUND_Y))

        self.slashes = pygame.sprite.Group()  # coups d'épée en cours
        self.effects = pygame.sprite.Group()  # particules et textes flottants
        self.events: list[str] = []           # ce qui s'est passé pendant l'image (pour les sons)
        self.shake_strength = self.shake_time = 0.0
        self.shake_duration = 1.0
        self.camera_x = 0
        self.completed = False
        self.boss_defeated = self.boss is None

    # ----------------------------------------------------------- propriétés
    @property
    def scrolls_collected(self) -> int:
        return self.total_scrolls - len(self.scrolls)

    @property
    def boss_alive(self) -> bool:
        return self.boss is not None and self.boss.alive()

    @property
    def objective(self) -> str:
        if self.scrolls:
            return "Récupère tous les parchemins"
        if self.boss_alive:
            return "Bats le Shogun pour ouvrir la sortie !"
        return "La porte est ouverte : fonce vers la sortie !"

    def add_attack(self, attacks: list) -> None:
        """Ajoute les shurikens ou le coup d'épée renvoyés par player.attack()."""
        for attack in attacks:
            if isinstance(attack, SwordSlash):
                self.slashes.add(attack)
            else:
                self.shurikens.add(attack)
        if attacks:
            self.events.append("sword" if isinstance(attacks[0], SwordSlash) else "shuriken")

    def tap(self, player: Player, direction: int) -> None:
        """Appui sur gauche / droite : deux appuis rapides font un dash (poussière + son)."""
        if player.tap(direction):
            dash_dust(self.effects, player)
            self.events.append("dash")

    def add_shake(self, strength: float, duration: float) -> None:
        """Fait trembler l'écran (le plus fort des tremblements en cours l'emporte)."""
        if strength >= self.shake_strength * (self.shake_time / max(self.shake_duration, 0.001)):
            self.shake_strength, self.shake_time, self.shake_duration = strength, duration, duration

    def shake_offset(self) -> tuple[int, int]:
        if self.shake_time <= 0:
            return 0, 0
        power = self.shake_strength * self.shake_time / self.shake_duration
        return round(random.uniform(-power, power)), round(random.uniform(-power, power))

    def damage_enemy(self, enemy, amount: int) -> int:
        """Blesse un ennemi; renvoie les points gagnés s'il est vaincu."""
        burst(self.effects, enemy.rect.center, (230, 230, 240), 6, 160)
        if enemy.max_hp > 1:  # dégâts affichés sur les ennemis résistants (boss, garde costaud)
            self.popup(f"-{amount:g}", (enemy.rect.centerx + random.randint(-12, 12), enemy.rect.top - 6),
                       (255, 150, 120))
        if not enemy.take_damage(amount):
            self.events.append("enemy_hit")
            return 0
        enemy.kill()
        burst(self.effects, enemy.rect.center, DANGER_COLOR, 18, 260)
        self.popup(f"+{enemy.points}", enemy.rect.midtop)
        if enemy is self.boss:
            self.boss_defeated = True
            self.events.append("boss_kill")
            self.add_shake(14, 0.7)
            burst(self.effects, enemy.rect.center, ACCENT_COLOR, 40, 360)
            self.popup("Shogun vaincu !", (enemy.rect.centerx, enemy.rect.top - 25), SUCCESS_COLOR)
        else:
            self.events.append("enemy_kill")
            self.add_shake(3, 0.12)
        return enemy.points

    def popup(self, text: str, center: tuple[int, int], color: tuple = ACCENT_COLOR) -> None:
        text_sprite = FloatingText(text, center, color)
        # Garde le texte à l'intérieur du niveau (ex. près de la porte, au bord droit)
        text_sprite.rect.right = min(text_sprite.rect.right, self.width - 4)
        text_sprite.rect.left = max(text_sprite.rect.left, 4)
        self.effects.add(text_sprite)

    # ---------------------------------------------------------- mise à jour
    def update(self, dt: float, keys: pygame.key.ScancodeWrapper, player: Player) -> int:
        """Met le niveau à jour; renvoie les points gagnés pendant cette image."""
        points = 0
        # Remarque : `events` n'est PAS vidé ici. Game le vide après avoir joué les sons,
        # sinon les attaques ajoutées juste avant (touche Espace) perdraient leur son.
        self.background.update(dt)  # nuages, pétales, lucioles, braises...
        self.shake_time = max(0.0, self.shake_time - dt)

        # 1. Plateformes mobiles d'abord, pour transporter le ninja.
        self.platforms.update(dt)
        platform = player.ground_platform
        if platform is not None and (platform.dx or platform.dy):
            player.carry(platform.dx, platform.dy)

        # 2. Déplacements
        player.update(keys, dt, self.platforms.sprites(), self.width)
        if player.landed and player.ground_platform is not None:  # petit nuage de poussière
            for side in (-1, 1):
                burst(self.effects, (player.rect.centerx + side * 10, player.rect.bottom - 2), (200, 190, 170), 3, 70)
        self.enemies.update(dt, player)
        self.scrolls.update(dt)
        self.items.update(dt)
        self.shurikens.update(dt)
        self.slashes.update(dt, player)
        self.enemy_projectiles.update(dt)
        self.effects.update(dt)

        # Son des nouveaux tirs ennemis (seulement s'ils sont près du ninja)
        for projectile in self.enemy_projectiles:
            if not getattr(projectile, "announced", False):
                projectile.announced = True
                if abs(projectile.rect.centerx - player.rect.centerx) < WIDTH:
                    self.events.append("fireball" if projectile.blocked_by_platforms else "arrow")

        # 3. Collisions
        # Les projectiles s'arrêtent sur les plateformes.
        for shuriken in pygame.sprite.groupcollide(self.shurikens, self.platforms, True, False):
            burst(self.effects, shuriken.rect.center, (200, 200, 210), 5, 120)
        for projectile in pygame.sprite.groupcollide(self.enemy_projectiles, self.platforms, False, False):
            if projectile.blocked_by_platforms:  # boules de feu : on peut s'abriter sous une plateforme
                projectile.kill()

        # Shuriken + ennemi : l'ennemi perd 1 point de vie (x force), le shuriken disparaît.
        for enemy, shurikens in pygame.sprite.groupcollide(self.enemies, self.shurikens, False, True).items():
            if enemy.alive():
                points += self.damage_enemy(enemy, sum(s.damage for s in shurikens))

        # Épée : 3 points de dégâts (x force), une seule fois par ennemi et par coup;
        # elle renvoie aussi les flèches et les boules de feu.
        for slash in self.slashes:
            for enemy in pygame.sprite.spritecollide(slash, self.enemies, False):
                if enemy not in slash.already_hit and enemy.alive():
                    slash.already_hit.add(enemy)
                    points += self.damage_enemy(enemy, slash.damage)
                    self.add_shake(2, 0.08)
            for projectile in pygame.sprite.spritecollide(slash, self.enemy_projectiles, True):
                burst(self.effects, projectile.rect.center, (255, 240, 160), 10, 200)
                self.popup("Paré !", projectile.rect.center, (180, 220, 255))
                self.events.append("deflect")

        # Ninja + parchemins / objets (chaque objet connaît son propre son)
        for scroll in pygame.sprite.spritecollide(player, self.scrolls, True):
            points += scroll.apply(player)
            burst(self.effects, scroll.rect.center, (240, 226, 186), 10, 150)
            self.popup(scroll.label, scroll.rect.center)
            self.events.append(scroll.sound)
        for item in pygame.sprite.spritecollide(player, self.items, True):
            points += item.apply(player)
            color = ENERGY_COLOR if isinstance(item, Energy) else ACCENT_COLOR
            self.popup(item.label, item.rect.center, color)
            self.events.append(item.sound)

        # Ninja + ennemis, flèches, boules de feu et pics : perte de vie.
        # Le ninja est repoussé à l'opposé de ce qui l'a touché.
        hitbox = pygame.sprite.collide_rect_ratio(0.8)
        sources = [enemy.rect.centerx for enemy in pygame.sprite.spritecollide(player, self.enemies, False, hitbox)]
        sources += [p.rect.centerx for p in pygame.sprite.spritecollide(player, self.enemy_projectiles, True, hitbox)]
        sources += [spike.rect.centerx for spike in self.spikes if spike.hitbox.colliderect(player.rect)]
        result = player.take_hit(sources[0]) if sources else None
        if result == "hurt":
            burst(self.effects, player.rect.center, (214, 40, 52), 14, 220)
            self.events.append("hurt")
            self.add_shake(7, 0.3)
        elif result == "blocked":  # le bouclier a absorbé le coup
            burst(self.effects, player.rect.center, (110, 190, 255), 16, 240)
            self.popup("Bloqué !", player.rect.midtop, (110, 190, 255))
            self.events.append("shield_block")
            self.add_shake(3, 0.15)

        # Lanternes = points de contrôle
        for lantern in self.lanterns:
            if player.rect.centerx >= lantern.rect.centerx and lantern.light():
                self.respawn_point = (lantern.rect.centerx, GROUND_Y)
                self.popup("Point de contrôle", lantern.rect.midtop, SUCCESS_COLOR)
                self.events.append("checkpoint")

        # Chute dans un trou
        if player.rect.top > HEIGHT:
            player.fall(self.respawn_point)
            self.events.append("hurt")
            self.add_shake(8, 0.35)

        # La porte s'ouvre quand tous les parchemins sont pris (et le boss vaincu).
        if self.door.locked and not self.scrolls and self.boss_defeated:
            self.door.unlock()
            self.popup("La sortie est ouverte !", self.door.rect.midtop, SUCCESS_COLOR)
            self.events.append("door_open")
        if not self.door.locked and player.rect.colliderect(self.door.rect):
            self.completed = True

        self._update_camera(player)
        return points

    def _update_camera(self, player: Player) -> None:
        """La caméra suit le ninja, sans sortir des bords du niveau."""
        target = player.rect.centerx - WIDTH // 2
        self.camera_x = max(0, min(target, self.width - WIDTH))

    # ------------------------------------------------------------ affichage
    def _draw_group(self, surface: pygame.Surface, group: pygame.sprite.Group) -> None:
        for sprite in group:
            if sprite.rect.right >= self.camera_x and sprite.rect.left <= self.camera_x + WIDTH:
                surface.blit(sprite.image, sprite.rect.move(-self.camera_x, 0))

    def draw(self, surface: pygame.Surface, player: Player) -> None:
        self.background.draw(surface, self.camera_x)
        surface.blit(self.door.image, self.door.rect.move(-self.camera_x, 0))
        self._draw_group(surface, self.lanterns)
        self._draw_group(surface, self.platforms)
        self._draw_group(surface, self.spikes)
        self._draw_group(surface, self.scrolls)
        self._draw_group(surface, self.items)
        self._draw_group(surface, self.enemies)
        for enemy in self.enemies:
            enemy.draw_extra(surface, self.camera_x)
        player.draw(surface, self.camera_x)
        self._draw_group(surface, self.shurikens)
        self._draw_group(surface, self.slashes)
        self._draw_group(surface, self.enemy_projectiles)
        self._draw_group(surface, self.effects)
