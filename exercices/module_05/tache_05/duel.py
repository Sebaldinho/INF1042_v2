"""Mode Duel 1v1 : Kage (ninja noir) contre Akai (ninja rouge).

- Le premier ninja qui en bat un autre 3 fois gagne le duel (au plus 5 rondes).
- Chaque fois qu'un ninja est vaincu, il devient plus fort pour la ronde suivante :
  plus de points de vie, plus de dégâts et un peu plus de vitesse.
- Toutes les 30 secondes de combat, un événement arrive pendant 8 secondes :
  « Ralenti » (le temps passe moins vite) ou « Sol de lave » (le sol brûle : il faut
  rester sur les plateformes).
- Des power-ups apparaissent régulièrement dans l'arène.
- L'adversaire peut être l'ordinateur (classe NinjaAI) ou un deuxième joueur.
"""

import math
import random

import pygame

from background import Background
from collectible import POWERUP_TYPES, Energy, Heart
from effects import FloatingText, burst, dash_dust
from platforms import PLATFORM_HEIGHT, Platform
from player import NINJA_COLORS, RIVAL_COLORS, Player
from settings import (
    CONTROLS,
    DANGER_COLOR,
    DUEL_EVENT_DURATION,
    DUEL_EVENT_INTERVAL,
    DUEL_HP,
    DUEL_INVINCIBILITY,
    DUEL_POWERUP_INTERVAL,
    DUEL_POWERUP_LIFETIME,
    DUEL_WINS,
    GROUND_HEIGHT,
    GROUND_Y,
    HEIGHT,
    LAVA_DAMAGE,
    LAVA_WARNING,
    MUTED_TEXT_COLOR,
    POWER_HP_BONUS,
    SLOWMO_FACTOR,
    SUCCESS_COLOR,
    TEXT_COLOR,
    WIDTH,
    ACCENT_COLOR,
)
from weapon import SwordSlash

# Arène symétrique : (x, y du dessus, largeur)
ARENA_PLATFORMS = [(100, 430, 140), (560, 430, 140), (310, 340, 180), (120, 250, 120), (560, 250, 120)]
SPAWNS = [(130, GROUND_Y), (670, GROUND_Y)]
ROUND_THEMES = ["castle", "forest", "village"]  # le décor change à chaque ronde
PLAYER_COLORS = [(110, 170, 255), (255, 110, 110)]  # couleur de chaque joueur dans le HUD
POWERUP_CHOICES = ["speed", "shield", "rage", "triple", "heart", "energy"]

# Niveau de l'ordinateur selon la difficulté choisie
AI_LEVELS = {
    "facile": {"reaction": 0.45, "accuracy": 0.35, "dodge": 0.15, "powerups": 0.3},
    "moyen": {"reaction": 0.28, "accuracy": 0.6, "dodge": 0.45, "powerups": 0.6},
    "difficile": {"reaction": 0.14, "accuracy": 0.85, "dodge": 0.75, "powerups": 0.9},
}


class VirtualKeys:
    """Imite pygame.key.get_pressed() : l'ordinateur « appuie » sur des touches."""

    def __init__(self) -> None:
        self.pressed: set[int] = set()

    def __getitem__(self, key: int) -> bool:
        return key in self.pressed


class Fighter(Player):
    """Ninja du duel : il a des points de vie au lieu de vies, et des victoires."""

    def __init__(self, name: str, spawn: tuple[int, int], colors: tuple, controls: dict, facing: int) -> None:
        super().__init__(spawn, 1, DUEL_INVINCIBILITY, colors, controls)
        self.name = name
        self.spawn = spawn
        self.start_facing = facing
        self.wins = 0
        self.max_hp = self.hp = DUEL_HP
        self.facing = facing

    def reset_for_round(self) -> None:
        """Nouvelle ronde : pleine vie (plus de vie s'il a été vaincu avant), retour au départ."""
        self.max_hp = DUEL_HP + POWER_HP_BONUS * self.power
        self.hp = self.max_hp
        self.buffs.clear()
        self.energy_timer = self.invincibility_timer = self.shoot_timer = self.throw_timer = 0.0
        self.respawn(self.spawn)
        self.facing = self.start_facing

    def gain_life(self) -> bool:
        """Le cœur soigne 3 PV en duel (polymorphisme : même objet, autre effet)."""
        if self.hp >= self.max_hp:
            return False
        self.hp = min(self.max_hp, self.hp + 3)
        return True

    def take_damage(self, amount: float, source_x: float | None) -> str | None:
        """Renvoie "hurt", "blocked" (bouclier) ou None (déjà invincible ou vaincu)."""
        if self.hp <= 0 or self.is_invincible:
            return None
        if self.block_with_shield(source_x):
            return "blocked"
        self.hp = max(0.0, self.hp - amount)
        self.invincibility_timer = self.invincibility_duration
        self.push_back(source_x, 0.8)
        return "hurt"


class NinjaAI:
    """L'ordinateur qui contrôle Akai : il s'approche, choisit son arme, esquive et attaque."""

    def __init__(self, fighter: Fighter, opponent: Fighter, level: str) -> None:
        self.me = fighter
        self.opponent = opponent
        self.params = AI_LEVELS[level]
        self.keys = VirtualKeys()
        self.rng = random.Random()
        self.think_timer = 0.5
        self.move = 0
        self.want_attack = False
        self.climb_target = None  # plateforme que l'ordinateur essaie d'atteindre
        self.seen_projectiles: set[int] = set()

    def update(self, dt: float, duel: "Duel") -> None:
        me = self.me
        # Esquive : un shuriken adverse arrive à sa hauteur -> sauter (selon son niveau)
        for shuriken in duel.shurikens:
            if shuriken.owner is self.opponent and id(shuriken) not in self.seen_projectiles:
                dx = me.rect.centerx - shuriken.rect.centerx
                close = abs(dx) < 160 and abs(shuriken.rect.centery - me.rect.centery) < 30
                if close and shuriken.velocity.x * dx > 0:
                    self.seen_projectiles.add(id(shuriken))
                    if self.rng.random() < self.params["dodge"]:
                        # Esquive : un saut, ou un dash à travers le shuriken (invincible pendant le dash)
                        if self.rng.random() < 0.5 and me.dash_cooldown == 0:
                            duel.dash(me, 1 if dx < 0 else -1)
                        else:
                            duel.jump(me)

        self.think_timer -= dt
        if self.think_timer <= 0:
            self.think_timer = self.params["reaction"] * self.rng.uniform(0.7, 1.3)
            self.decide(duel)

        # Double saut pour atteindre une plateforme plus haute
        target = self.climb_target
        if target is not None and not me.on_ground and me.jumps_left > 0 and me.velocity_y > -120 \
                and me.rect.bottom > target.rect.top + 4 and abs(me.rect.centerx - target.rect.centerx) < target.rect.width:
            duel.jump(me)

        self.keys.pressed = set()
        if self.move < 0:
            self.keys.pressed.add(me.controls["left"][0])
        elif self.move > 0:
            self.keys.pressed.add(me.controls["right"][0])
        if self.want_attack:
            self.want_attack = False
            duel.add_attack(me.attack())

    def _nearest(self, sprites) -> pygame.sprite.Sprite | None:
        me = self.me.rect.center
        return min(sprites, key=lambda s: math.dist(me, s.rect.center), default=None)

    def decide(self, duel: "Duel") -> None:
        me, opp, rng = self.me, self.opponent, self.rng
        dx = opp.rect.centerx - me.rect.centerx
        dy = opp.rect.bottom - me.rect.bottom   # négatif : l'adversaire est plus haut
        target_x = None
        self.climb_target = None

        if duel.lava_danger:
            # Sol de lave (ou bientôt) : monter sur la plateforme la plus proche et y rester
            standing = me.on_ground and me.ground_platform is not None and not me.ground_platform.is_ground
            if not standing:
                platform = self._nearest([p for p in duel.platforms if not p.is_ground])
                target_x = platform.rect.centerx
                self.climb_target = platform
                if abs(platform.rect.centerx - me.rect.centerx) < platform.rect.width // 2 and me.on_ground:
                    duel.jump(me)
        else:
            power_up = self._nearest(duel.items)
            if power_up is not None and math.dist(power_up.rect.center, me.rect.center) < 320 \
                    and rng.random() < self.params["powerups"]:
                target_x = power_up.rect.centerx
                if power_up.rect.centery < me.rect.top - 10 and abs(target_x - me.rect.centerx) < 90 and me.on_ground:
                    duel.jump(me)

        # Choix de l'arme : l'épée de près, le shuriken de loin
        wanted = "sword" if abs(dx) < 150 and abs(dy) < 60 else "shuriken"
        if me.weapon != wanted and rng.random() < 0.7:
            duel.switch_weapon(me)

        if target_x is None:
            desired = 45 if me.weapon == "sword" else 230
            if abs(dx) > desired + 25:
                self.move = 1 if dx > 0 else -1
            elif me.weapon == "shuriken" and abs(dx) < desired - 90:
                away = -1 if dx > 0 else 1
                near_wall = me.rect.left < 40 if away < 0 else me.rect.right > WIDTH - 40
                self.move = -away if near_wall else away
            else:
                self.move = 0
            # Loin de l'adversaire avec l'épée : se rapprocher d'un coup avec un dash
            if me.weapon == "sword" and 160 < abs(dx) < 420 and abs(dy) < 40 and rng.random() < 0.25:
                duel.dash(me, 1 if dx > 0 else -1)
            # Suivre l'adversaire en hauteur
            if dy < -70 and me.on_ground and rng.random() < 0.7:
                duel.jump(me)
            elif dy > 70 and me.on_ground and me.ground_platform is not None \
                    and not me.ground_platform.is_ground and rng.random() < 0.6:
                me.drop_down()
        else:
            gap = target_x - me.rect.centerx
            self.move = 0 if abs(gap) < 12 else (1 if gap > 0 else -1)

        if self.move == 0:
            me.face(1 if dx > 0 else -1)
        facing_opponent = me.facing * dx > 0 or (self.move == 0 and dx != 0)
        reach = 80 if me.weapon == "sword" else 480
        if facing_opponent and abs(dy) < 45 and abs(dx) < reach and rng.random() < self.params["accuracy"]:
            self.want_attack = True


class Duel:
    """Une partie de duel : arène, rondes, événements, power-ups, collisions et affichage."""

    def __init__(self, vs_cpu: bool, ai_level: str = "moyen") -> None:
        self.vs_cpu = vs_cpu
        self.ai_level = ai_level
        p1_controls = CONTROLS["adventure"] if vs_cpu else CONTROLS["p1"]
        self.fighters = [
            Fighter("Kage" if vs_cpu else "Joueur 1", SPAWNS[0], NINJA_COLORS, p1_controls, 1),
            Fighter("Akai" if vs_cpu else "Joueur 2", SPAWNS[1], RIVAL_COLORS, CONTROLS["p2"], -1),
        ]
        self.ai = NinjaAI(self.fighters[1], self.fighters[0], ai_level) if vs_cpu else None
        self.humans = [self.fighters[0]] if vs_cpu else list(self.fighters)
        self.font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 24)
        self.big_font = pygame.font.Font(None, 84)
        self.medium_font = pygame.font.Font(None, 54)

        self.round = 1
        self.phase = "countdown"     # countdown -> fight -> round_over -> (countdown | match_over)
        self.phase_timer = 3.0
        self.round_winner = None
        self.winner = None
        self.events: list[str] = []  # sons à jouer (vidé par Game)
        self.banner = ("", (255, 255, 255), 0.0)  # message au centre de l'écran
        self.event_clock = DUEL_EVENT_INTERVAL     # secondes avant le prochain événement
        self.active_event = None                   # "slowmo", "lava" ou None
        self.event_timer = 0.0
        self.lava_warning = 0.0
        self.last_event = None
        self.powerup_timer = 4.0
        self.shake_strength = self.shake_time = 0.0
        self.shake_duration = 1.0
        self.time = 0.0
        self.build_arena()
        self.events.append("countdown")

    # ------------------------------------------------------------- arène
    def build_arena(self) -> None:
        self.theme = ROUND_THEMES[(self.round - 1) % len(ROUND_THEMES)]
        self.background = Background(self.theme)
        self.platforms = pygame.sprite.Group(Platform((0, GROUND_Y, WIDTH, GROUND_HEIGHT), self.theme, is_ground=True))
        for x, y, w in ARENA_PLATFORMS:
            self.platforms.add(Platform((x, y, w, PLATFORM_HEIGHT), self.theme))
        self.shurikens = pygame.sprite.Group()
        self.slashes = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.effects = pygame.sprite.Group()
        for fighter in self.fighters:
            fighter.reset_for_round()

    # ----------------------------------------------------------- propriétés
    @property
    def slow_motion(self) -> bool:
        return self.active_event == "slowmo"

    @property
    def lava_danger(self) -> bool:
        return self.active_event == "lava" or self.lava_warning > 0

    def other(self, fighter: Fighter) -> Fighter:
        return self.fighters[1] if fighter is self.fighters[0] else self.fighters[0]

    # -------------------------------------------------------------- actions
    def popup(self, text: str, center: tuple[int, int], color: tuple) -> None:
        sprite = FloatingText(text, center, color)
        sprite.rect.clamp_ip(pygame.Rect(4, 0, WIDTH - 8, HEIGHT))
        self.effects.add(sprite)

    def show_banner(self, text: str, color: tuple, duration: float) -> None:
        self.banner = (text, color, duration)

    def add_shake(self, strength: float, duration: float) -> None:
        if strength >= self.shake_strength * (self.shake_time / max(self.shake_duration, 0.001)):
            self.shake_strength, self.shake_time, self.shake_duration = strength, duration, duration

    def shake_offset(self) -> tuple[int, int]:
        if self.shake_time <= 0:
            return 0, 0
        power = self.shake_strength * self.shake_time / self.shake_duration
        return round(random.uniform(-power, power)), round(random.uniform(-power, power))

    def jump(self, fighter: Fighter) -> None:
        kind = fighter.request_jump()
        if kind:
            self.events.append(kind)

    def tap(self, fighter: Fighter, direction: int) -> None:
        """Deux appuis rapides sur gauche (ou droite) : dash."""
        if fighter.tap(direction):
            self._dash_started(fighter)

    def dash(self, fighter: Fighter, direction: int) -> None:
        """Dash direct (utilisé par l'ordinateur)."""
        if fighter.dash(direction):
            self._dash_started(fighter)

    def _dash_started(self, fighter: Fighter) -> None:
        dash_dust(self.effects, fighter)
        self.events.append("dash")

    def switch_weapon(self, fighter: Fighter) -> None:
        fighter.switch_weapon()
        self.events.append("weapon")

    def add_attack(self, attacks: list) -> None:
        for attack in attacks:
            (self.slashes if isinstance(attack, SwordSlash) else self.shurikens).add(attack)
        if attacks:
            self.events.append("sword" if isinstance(attacks[0], SwordSlash) else "shuriken")

    def handle_key(self, key: int) -> None:
        """Touches enfoncées (saut, descente, attaque, arme) des joueurs humains."""
        if self.phase != "fight":
            return
        for fighter in self.humans:
            controls = fighter.controls
            if key in controls["jump"]:
                self.jump(fighter)
            elif key in controls["down"]:
                fighter.drop_down()
            elif key in controls["left"]:
                self.tap(fighter, -1)
            elif key in controls["right"]:
                self.tap(fighter, 1)
            elif key in controls["attack"]:
                self.add_attack(fighter.attack())
            elif key in controls["switch"]:
                self.switch_weapon(fighter)

    def hit(self, target: Fighter, damage: float, source_x: float) -> None:
        result = target.take_damage(damage, source_x)
        if result == "hurt":
            self.popup(f"-{damage:g}", (target.rect.centerx + random.randint(-10, 10), target.rect.top - 8), (255, 130, 110))
            burst(self.effects, target.rect.center, DANGER_COLOR, 12, 220)
            self.events.append("enemy_hit")
            self.add_shake(4, 0.18)
        elif result == "blocked":
            self.popup("Bloqué !", target.rect.midtop, (110, 190, 255))
            burst(self.effects, target.rect.center, (110, 190, 255), 14, 220)
            self.events.append("shield_block")

    # ---------------------------------------------------------- mise à jour
    def update(self, dt: float, keys) -> None:
        self.time += dt
        self.shake_time = max(0.0, self.shake_time - dt)
        text, color, remaining = self.banner
        self.banner = (text, color, remaining - dt)
        world_dt = dt * (SLOWMO_FACTOR if self.slow_motion else 1.0)
        self.background.update(world_dt)
        self.effects.update(world_dt)

        if self.phase != "fight":
            self._update_between_rounds(dt, world_dt)
            return

        self._update_events(dt)
        self._spawn_powerups(dt)

        # Attaque en continu tant que la touche est enfoncée (joueurs humains)
        for fighter in self.humans:
            if fighter.pressed(keys, "attack"):
                self.add_attack(fighter.attack())
        if self.ai is not None:
            self.ai.update(world_dt, self)

        platforms = self.platforms.sprites()
        for fighter in self.fighters:
            fighter_keys = self.ai.keys if self.ai is not None and fighter is self.ai.me else keys
            fighter.update(fighter_keys, world_dt, platforms, WIDTH)
            if fighter.landed:
                for side in (-1, 1):
                    burst(self.effects, (fighter.rect.centerx + side * 10, fighter.rect.bottom - 2), (200, 190, 170), 3, 70)
        self.shurikens.update(world_dt)
        for slash in self.slashes:
            slash.update(world_dt, slash.owner)
        self.items.update(world_dt)

        self._collisions()
        self._update_lava()

        for fighter in self.fighters:
            if fighter.hp <= 0:
                self._end_round(loser=fighter)
                break

    def _collisions(self) -> None:
        # Shurikens : bloqués par les plateformes, touchent l'autre ninja
        for shuriken in pygame.sprite.groupcollide(self.shurikens, self.platforms, True, False):
            burst(self.effects, shuriken.rect.center, (200, 200, 210), 5, 120)
        for shuriken in list(self.shurikens):
            target = self.other(shuriken.owner)
            if shuriken.rect.colliderect(target.rect.inflate(-6, -6)):
                shuriken.kill()
                self.hit(target, shuriken.damage, shuriken.rect.centerx)
        # Épée : touche l'autre ninja une fois par coup et pare ses shurikens
        for slash in self.slashes:
            target = self.other(slash.owner)
            if target not in slash.already_hit and slash.rect.colliderect(target.rect):
                slash.already_hit.add(target)
                self.hit(target, slash.damage, slash.owner.rect.centerx)
            for shuriken in pygame.sprite.spritecollide(slash, self.shurikens, False):
                if shuriken.owner is not slash.owner:
                    shuriken.kill()
                    burst(self.effects, shuriken.rect.center, (255, 240, 160), 10, 200)
                    self.popup("Paré !", shuriken.rect.center, (180, 220, 255))
                    self.events.append("deflect")
        # Power-ups ramassés
        for fighter in self.fighters:
            for item in pygame.sprite.spritecollide(fighter, self.items, True):
                item.apply(fighter)
                self.popup(item.label, (fighter.rect.centerx, fighter.rect.top - 12), ACCENT_COLOR)
                self.events.append(item.sound)

    def _update_lava(self) -> None:
        if self.active_event != "lava":
            return
        for fighter in self.fighters:
            platform = fighter.ground_platform
            if fighter.on_ground and platform is not None and platform.is_ground:
                # Le sol brûle : le ninja rebondit toujours, et perd des PV s'il n'est pas invincible
                fighter.velocity_y = -760
                fighter.on_ground = False
                fighter.ground_platform = None
                burst(self.effects, fighter.rect.midbottom, (255, 140, 40), 14, 200)
                if not fighter.is_invincible:
                    fighter.hp = max(0.0, fighter.hp - LAVA_DAMAGE)
                    fighter.invincibility_timer = 0.9
                    self.popup(f"-{LAVA_DAMAGE} (lave)", fighter.rect.midtop, (255, 150, 60))
                    self.events.append("lava")
                    self.add_shake(5, 0.2)

    def _update_events(self, dt: float) -> None:
        """Toutes les 30 s : ralenti ou sol de lave pendant 8 s."""
        self.event_clock -= dt
        if self.active_event is not None:
            self.event_timer -= dt
            if self.event_timer <= 0:
                self.active_event = None
                self.show_banner("Retour à la normale", SUCCESS_COLOR, 1.2)
        elif self.lava_warning > 0:
            self.lava_warning -= dt
            if self.lava_warning <= 0:
                self.active_event = "lava"
                self.event_timer = DUEL_EVENT_DURATION
                self.show_banner("SOL DE LAVE !", (255, 120, 40), 1.5)
        elif self.event_clock <= 0:
            self.event_clock = DUEL_EVENT_INTERVAL
            # Au hasard, mais le même événement ne revient pas deux fois de suite trop souvent
            choice = random.choice(["slowmo", "lava"])
            if choice == self.last_event and random.random() < 0.7:
                choice = "lava" if choice == "slowmo" else "slowmo"
            self.last_event = choice
            if choice == "lava":
                self.lava_warning = LAVA_WARNING
                self.show_banner("Le sol va devenir de la lave !", (255, 160, 60), LAVA_WARNING)
                self.events.append("lava_warning")
            else:
                self.active_event = "slowmo"
                self.event_timer = DUEL_EVENT_DURATION
                self.show_banner("RALENTI !", (150, 200, 255), 1.5)
                self.events.append("slowmo")

    def _spawn_powerups(self, dt: float) -> None:
        self.powerup_timer -= dt
        if self.powerup_timer > 0 or len(self.items) >= 2:
            return
        self.powerup_timer = DUEL_POWERUP_INTERVAL
        spots = [(p.rect.centerx, p.rect.top - 24) for p in self.platforms if not p.is_ground]
        spots += [(260, GROUND_Y - 24), (400, GROUND_Y - 24), (540, GROUND_Y - 24)]
        free = [s for s in spots if all(math.dist(s, item.rect.center) > 40 for item in self.items)]
        if not free:
            return
        center = random.choice(free)
        kind = random.choice(POWERUP_CHOICES)
        if kind == "heart":
            item = Heart(center, DUEL_POWERUP_LIFETIME)
        elif kind == "energy":
            item = Energy(center, DUEL_POWERUP_LIFETIME)
        else:
            item = POWERUP_TYPES[kind](center, DUEL_POWERUP_LIFETIME)
        self.items.add(item)
        burst(self.effects, center, (255, 240, 180), 10, 120)

    def _end_round(self, loser: Fighter) -> None:
        winner = self.other(loser)
        winner.wins += 1
        loser.power += 1  # chaque défaite rend le ninja un peu plus fort
        self.round_winner = winner
        self.active_event = None
        self.lava_warning = 0.0
        burst(self.effects, loser.rect.center, DANGER_COLOR, 30, 320)
        burst(self.effects, loser.rect.center, (255, 255, 255), 16, 200)
        self.add_shake(10, 0.5)
        self.events.append("enemy_kill")
        self.phase = "round_over"
        self.phase_timer = 3.0
        if winner.wins >= DUEL_WINS:
            self.show_banner(f"{winner.name} gagne le duel !", ACCENT_COLOR, 3.0)
            self.events.append("victory")
        else:
            self.show_banner(f"{winner.name} gagne la ronde !", ACCENT_COLOR, 3.0)
            self.events.append("round_win")

    def _update_between_rounds(self, dt: float, world_dt: float) -> None:
        empty = VirtualKeys()
        for fighter in self.fighters:
            fighter.update(empty, world_dt, self.platforms.sprites(), WIDTH)
        previous = math.ceil(self.phase_timer)
        self.phase_timer -= dt
        if self.phase == "countdown":
            if 0 < math.ceil(self.phase_timer) < previous:
                self.events.append("countdown")
            if self.phase_timer <= 0:
                self.phase = "fight"
                self.show_banner("Combat !", (255, 90, 70), 0.9)
                self.events.append("fight")
        elif self.phase == "round_over" and self.phase_timer <= 0:
            if self.round_winner.wins >= DUEL_WINS:
                self.phase = "match_over"
                self.winner = self.round_winner
            else:
                self.round += 1
                self.build_arena()
                self.phase = "countdown"
                self.phase_timer = 3.0
                self.events.extend(["stronger", "countdown"])
                loser = self.other(self.round_winner)
                self.popup(f"{loser.name} devient plus fort ! (Force {loser.power})", (WIDTH // 2, 200), (255, 200, 120))

    # ------------------------------------------------------------ affichage
    def draw(self, surface: pygame.Surface) -> None:
        self.background.draw(surface, 0)
        for platform in self.platforms:
            surface.blit(platform.image, platform.rect)
            if platform.is_ground and (self.active_event == "lava" or self.lava_warning > 0):
                self._draw_lava(surface, platform.rect)
        for item in self.items:
            surface.blit(item.image, item.rect)
        for fighter in self.fighters:
            if fighter.hp > 0 or self.phase != "round_over":
                fighter.draw(surface, 0)
            self._draw_overhead(surface, fighter)
        for group in (self.shurikens, self.slashes, self.effects):
            for sprite in group:
                surface.blit(sprite.image, sprite.rect)
        if self.slow_motion:  # teinte bleutée pendant le ralenti
            tint = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            tint.fill((60, 110, 200, 55))
            surface.blit(tint, (0, 0))

    def _draw_lava(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        if self.active_event != "lava":  # avertissement : le sol clignote en orange
            if int(self.time * 6) % 2 == 0:
                warning = pygame.Surface(rect.size, pygame.SRCALPHA)
                warning.fill((255, 120, 30, 110))
                surface.blit(warning, rect)
            return
        lava = pygame.Surface(rect.size, pygame.SRCALPHA)
        lava.fill((210, 60, 20, 245))
        for x in range(0, rect.width, 6):  # surface de la lave qui ondule
            y = 4 + 3 * math.sin(self.time * 4 + x * 0.05)
            pygame.draw.line(lava, (255, 170, 50), (x, y), (x, rect.height), 2)
            pygame.draw.line(lava, (230, 90, 30), (x + 3, y + 8), (x + 3, rect.height), 3)
        pygame.draw.rect(lava, (255, 230, 120), (0, 0, rect.width, 4))
        surface.blit(lava, rect)
        for i in range(10):  # bulles
            bx = (i * 83 + int(self.time * 30)) % rect.width
            by = rect.top + 10 + (i * 17 + int(self.time * 40)) % 40
            pygame.draw.circle(surface, (255, 200, 90), (rect.left + bx, by), 3 + i % 3, 1)

    def _draw_overhead(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Petite barre de vie au-dessus de chaque ninja (toujours visible)."""
        index = self.fighters.index(fighter)
        x, y = fighter.rect.centerx - 22, fighter.rect.top - 14
        pygame.draw.rect(surface, (20, 16, 24), (x - 1, y - 1, 46, 7))
        ratio = max(0.0, fighter.hp / fighter.max_hp)
        pygame.draw.rect(surface, PLAYER_COLORS[index], (x, y, round(44 * ratio), 5))
        for p in range(fighter.power):  # étoiles de force
            px = fighter.rect.centerx - (fighter.power - 1) * 6 + p * 12
            pygame.draw.polygon(surface, ACCENT_COLOR, [(px, y - 11), (px + 3, y - 5), (px - 3, y - 5)])
            pygame.draw.polygon(surface, ACCENT_COLOR, [(px, y - 3), (px + 3, y - 9), (px - 3, y - 9)])

    def draw_hud(self, surface: pygame.Surface) -> None:
        """Barre du haut : nom, vie, victoires et force de chaque ninja, ronde et prochain événement."""
        bar = pygame.Surface((WIDTH, 56), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 150))
        surface.blit(bar, (0, 0))
        for index, fighter in enumerate(self.fighters):
            right = index == 1
            color = PLAYER_COLORS[index]
            label = fighter.name + ("  (ordinateur)" if right and self.vs_cpu else "")
            name = self.small_font.render(label, True, color)
            surface.blit(name, (WIDTH - 14 - name.get_width(), 5) if right else (14, 5))
            bar_x = WIDTH - 14 - 230 if right else 14
            pygame.draw.rect(surface, (30, 24, 34), (bar_x, 25, 230, 12), border_radius=4)
            fill = round(226 * max(0.0, fighter.hp / fighter.max_hp))
            fill_x = bar_x + 2 + (226 - fill if right else 0)
            pygame.draw.rect(surface, color, (fill_x, 27, fill, 8), border_radius=3)
            hp = self.small_font.render(f"{math.ceil(fighter.hp)}/{fighter.max_hp}", True, TEXT_COLOR)
            surface.blit(hp, (bar_x + 230 - hp.get_width(), 38) if not right else (bar_x, 38))
            for w in range(DUEL_WINS):  # victoires
                cx = (WIDTH - 24 - w * 18) if right else (24 + w * 18)
                pygame.draw.circle(surface, ACCENT_COLOR if w < fighter.wins else (70, 64, 80), (cx, 46), 6)
            if fighter.power:
                force = self.small_font.render(f"Force {fighter.power}", True, ACCENT_COLOR)
                surface.blit(force, (bar_x + 80 if not right else bar_x + 150 - force.get_width(), 38))

        title = self.font.render(f"Ronde {self.round}", True, TEXT_COLOR)
        surface.blit(title, title.get_rect(center=(WIDTH // 2, 14)))
        if self.active_event == "slowmo":
            info, color = f"RALENTI : {math.ceil(self.event_timer)} s", (150, 200, 255)
        elif self.active_event == "lava":
            info, color = f"SOL DE LAVE : {math.ceil(self.event_timer)} s", (255, 140, 60)
        elif self.lava_warning > 0:
            info, color = f"Lave dans {math.ceil(self.lava_warning)} s !", (255, 160, 60)
        else:
            info, color = f"Événement dans {max(0, math.ceil(self.event_clock))} s", MUTED_TEXT_COLOR
        text = self.small_font.render(info, True, color)
        surface.blit(text, text.get_rect(center=(WIDTH // 2, 40)))

    def draw_banner(self, surface: pygame.Surface) -> None:
        """Gros message au centre : compte à rebours, « Combat ! », gagnant de la ronde..."""
        if self.phase == "countdown":
            number = max(1, math.ceil(self.phase_timer))
            self._big_text(surface, str(number), ACCENT_COLOR, 250)
            sub = self.font.render(f"Ronde {self.round}", True, TEXT_COLOR)
            surface.blit(sub, sub.get_rect(center=(WIDTH // 2, 310)))
            return
        text, color, remaining = self.banner
        if remaining > 0 and text:
            self._big_text(surface, text, color, 240, alpha=min(255, int(remaining * 400)))

    def _big_text(self, surface: pygame.Surface, text: str, color: tuple, y: int, alpha: int = 255) -> None:
        font = self.big_font if len(text) < 18 else self.medium_font  # texte long : plus petit
        shadow = font.render(text, True, (0, 0, 0))
        image = font.render(text, True, color)
        shadow.set_alpha(alpha)
        image.set_alpha(alpha)
        surface.blit(shadow, shadow.get_rect(center=(WIDTH // 2 + 3, y + 3)))
        surface.blit(image, image.get_rect(center=(WIDTH // 2, y)))
