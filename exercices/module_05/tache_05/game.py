"""Classe Game : boucle de jeu, états (menus, aventure, duel, pause, niveau terminé,
Game Over, victoire), affichage des informations (HUD) et sauvegarde.

Les menus se contrôlent à la souris (clic) ou au clavier (flèches / W-S puis Entrée).
"""

import json
import math

import pygame

from background import Background
from collectible import POWERUP_TYPES, Coin, Energy, Heart, Scroll
from duel import Duel
from level import Level
from levels import LEVELS
from player import Player, build_ninja_frame
from settings import (
    ACCENT_COLOR,
    BOSS_BAR_COLOR,
    DANGER_COLOR,
    DIFFICULTIES,
    DIFFICULTY_ORDER,
    ENERGY_COLOR,
    ENERGY_DURATION,
    FPS,
    HEART_COLOR,
    HEIGHT,
    LEVEL_BONUS,
    MUTED_TEXT_COLOR,
    SAVE_FILE,
    SUCCESS_COLOR,
    TEXT_COLOR,
    TITLE,
    WEAPON_NAMES,
    WIDTH,
)
from sound import SoundManager
from ui import Button, Menu

# États possibles du jeu
MENU = "menu"
MODE_SELECT = "mode_select"      # Aventure ou Duel
DIFFICULTY = "difficulty"
HOW_TO_PLAY = "how_to_play"
SETTINGS = "settings"
PLAYING = "playing"              # aventure en cours
DUEL = "duel"                    # duel en cours
PAUSED = "paused"
LEVEL_COMPLETE = "level_complete"
GAME_OVER = "game_over"
VICTORY = "victory"
DUEL_OVER = "duel_over"

MENU_STATES = (MENU, MODE_SELECT, DIFFICULTY, HOW_TO_PLAY, SETTINGS)
ON_COLOR = (40, 130, 70)
OFF_COLOR = (140, 40, 50)
VOLUMES = [0.0, 0.25, 0.5, 0.75, 1.0]
WEAPON_BUTTON = pygame.Rect(12, HEIGHT - 60, 150, 48)              # « changer d'arme » (joueur 1)
WEAPON_BUTTON_P2 = pygame.Rect(WIDTH - 162, HEIGHT - 60, 150, 48)  # arme du joueur 2 / de l'ordinateur
AI_DESCRIPTIONS = {
    "facile": "Réagit lentement et vise mal",
    "moyen": "Esquive parfois, vise bien",
    "difficile": "Réagit vite, esquive souvent, vise juste",
}


# --------------------------------------------------------------- sauvegarde
def load_save() -> dict:
    """Lit les meilleurs scores et les paramètres; valeurs par défaut si le fichier manque."""
    data = {"best_scores": {key: 0 for key in DIFFICULTY_ORDER}, "show_hud": True, "sound_on": True, "volume": 0.75,
            "fullscreen": False}
    try:
        with open(SAVE_FILE, encoding="utf-8") as file:
            saved = json.load(file)
        if "best_score" in saved:  # ancien format (un seul score) : on le garde en « moyen »
            data["best_scores"]["moyen"] = int(saved["best_score"])
        for key, value in saved.get("best_scores", {}).items():
            if key in data["best_scores"]:
                data["best_scores"][key] = int(value)
        data["show_hud"] = bool(saved.get("show_hud", True))
        data["sound_on"] = bool(saved.get("sound_on", True))
        data["fullscreen"] = bool(saved.get("fullscreen", False))
        volume = float(saved.get("volume", 0.75))
        data["volume"] = min(VOLUMES, key=lambda v: abs(v - volume))  # valeur permise la plus proche (0 % compris)
    except (OSError, ValueError, AttributeError, TypeError):
        pass  # pas encore de fichier, ou fichier abîmé
    return data


def write_save(data: dict) -> None:
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
    except OSError:
        pass  # le jeu continue même si l'enregistrement échoue


class Game:
    def __init__(self) -> None:
        pygame.mixer.pre_init(22050, -16, 1, 512)  # son mono, petit tampon = peu de délai
        pygame.init()
        self.save = load_save()
        pygame.display.set_caption(TITLE)
        self.screen = None
        self.set_fullscreen(self.save["fullscreen"])
        self.world = pygame.Surface((WIDTH, HEIGHT))  # le niveau est dessiné ici, puis secoué
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 72)
        self.title_font = pygame.font.Font(None, 100)
        self.menu_background = Background("village")
        self.menu_ninja = pygame.transform.scale_by(build_ninja_frame("throw"), 3)
        self.item_icons = [cls((0, 0)).image for cls in (Scroll, Coin, Heart, Energy)]
        self.powerup_icons = {kind: cls((0, 0)).image for kind, cls in POWERUP_TYPES.items()}

        self.sound = SoundManager(self.save["sound_on"], self.save["volume"])
        self.weapon_icons = self._build_weapon_icons()
        self.difficulty = "moyen"
        self.game_mode = "adventure"      # "adventure" ou "duel"
        self.difficulty_purpose = "adventure"
        self.duel = None
        self.duel_vs_cpu = True
        self.how_to_page = 0
        self.new_record = False
        self.running = True
        self.time = 0.0

        self.mode_menu = Menu([
            ("adventure", Button("Aventure", (WIDTH // 2, 220), (520, 70), (60, 50, 100),
                                 "3 niveaux : parchemins, pièges et boss final")),
            ("duel_cpu", Button("Duel contre l'ordinateur", (WIDTH // 2, 305), (520, 70), (120, 40, 50),
                                "1v1 contre Akai : le premier à 3 victoires gagne")),
            ("duel_2p", Button("Duel à deux joueurs", (WIDTH // 2, 390), (520, 70), (130, 70, 40),
                               "Même clavier : WASD + Espace contre flèches + L")),
            ("back", Button("Retour", (WIDTH // 2, 495), (220, 48))),
        ])
        self.how_to_menu = Menu([
            ("page", Button("Page suivante", (WIDTH // 2 - 125, 545), (230, 46))),
            ("back", Button("Retour", (WIDTH // 2 + 125, 545), (230, 46))),
        ])
        self.main_menu = Menu([
            ("play", Button("Jouer", (WIDTH // 2, 255))),
            ("how_to_play", Button("Comment jouer", (WIDTH // 2, 325))),
            ("settings", Button("Paramètres", (WIDTH // 2, 395))),
            ("quit", Button("Quitter", (WIDTH // 2, 465))),
        ])
        self.pause_menu = Menu([
            ("resume", Button("Reprendre", (WIDTH // 2, 330))),
            ("menu", Button("Menu principal", (WIDTH // 2, 400))),
        ])
        self.next_level_menu = Menu([("next", Button("Niveau suivant", (WIDTH // 2, 450)))])
        self.end_menu = Menu([
            ("replay", Button("Rejouer", (WIDTH // 2 - 130, 480), (230, 52))),
            ("menu", Button("Menu principal", (WIDTH // 2 + 130, 480), (230, 52))),
        ])
        self.build_difficulty_menu()
        self.build_settings_menu()
        self.state = MENU
        self.new_game()

    # ------------------------------------------------------------ affichage
    def set_fullscreen(self, fullscreen: bool) -> bool:
        """Passe en plein écran ou en fenêtre; renvoie le mode réellement obtenu.

        Le jeu est toujours dessiné en 800 x 600 : l'option SCALED de pygame l'agrandit
        pour remplir l'écran (avec des bandes noires sur les côtés si l'écran est plus
        large) et convertit aussi la position de la souris. Les clics restent justes.
        """
        flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else 0)
        try:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
            return fullscreen
        except pygame.error:
            pass
        # Plein écran (ou agrandissement) refusé par l'ordinateur : fenêtre simple 800 x 600.
        try:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
        except pygame.error:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        return False

    def toggle_fullscreen(self) -> None:
        """Touche F11 ou bouton des Paramètres : bascule plein écran / fenêtre et l'enregistre."""
        self.save["fullscreen"] = self.set_fullscreen(not self.save["fullscreen"])
        write_save(self.save)
        if self.state == SETTINGS:
            self.build_settings_menu(self.settings_menu.index)

    # ------------------------------------------------------------- menus
    def build_difficulty_menu(self) -> None:
        """Choix Facile / Moyen / Difficile : pour l'aventure, ou pour la force de l'ordinateur en duel."""
        buttons = []
        for i, key in enumerate(DIFFICULTY_ORDER):
            mode = DIFFICULTIES[key]
            if self.difficulty_purpose == "duel":
                subtitle = AI_DESCRIPTIONS[key]
            else:
                subtitle = f"{mode['description']}   ·   Record : {self.save['best_scores'][key]}"
            buttons.append((key, Button(mode["label"], (WIDTH // 2, 215 + i * 88), (520, 70), mode["color"], subtitle)))
        buttons.append(("back", Button("Retour", (WIDTH // 2, 500), (220, 48))))
        self.difficulty_menu = Menu(buttons)
        self.difficulty_menu.index = DIFFICULTY_ORDER.index(self.difficulty)
        self.difficulty_menu._refresh()

    def build_settings_menu(self, selected: int = 0) -> None:
        hud, sound, full = self.save["show_hud"], self.save["sound_on"], self.save["fullscreen"]
        volume = round(self.save["volume"] * 100)
        size = (230, 48)
        self.settings_menu = Menu([
            ("hud", Button(f"HUD : {'ON' if hud else 'OFF'}", (WIDTH // 2 + 130, 190), size,
                           ON_COLOR if hud else OFF_COLOR)),
            ("sound", Button(f"Son : {'ON' if sound else 'OFF'}", (WIDTH // 2 + 130, 270), size,
                             ON_COLOR if sound else OFF_COLOR)),
            ("volume", Button(f"Volume : {volume} %", (WIDTH // 2 + 130, 340), size,
                              (60, 70, 120) if sound else (60, 60, 70))),
            ("fullscreen", Button(f"Plein écran : {'ON' if full else 'OFF'}", (WIDTH // 2 + 130, 410), size,
                                  ON_COLOR if full else OFF_COLOR)),
            ("back", Button("Retour", (WIDTH // 2, 530), (220, 48))),
        ])
        self.settings_menu.index = selected
        self.settings_menu._refresh()

    @staticmethod
    def _build_weapon_icons() -> dict:
        """Petites images des armes pour le bouton « changer d'arme »."""
        shuriken = pygame.Surface((30, 30), pygame.SRCALPHA)
        points = []
        for i in range(8):
            radius = 14 if i % 2 == 0 else 4
            angle = i * math.pi / 4 + math.pi / 8
            points.append((15 + math.cos(angle) * radius, 15 + math.sin(angle) * radius))
        pygame.draw.polygon(shuriken, (210, 214, 228), points)
        pygame.draw.circle(shuriken, (40, 42, 56), (15, 15), 3)
        sword = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.line(sword, (230, 236, 248), (8, 22), (28, 2), 4)       # lame
        pygame.draw.line(sword, (200, 170, 60), (5, 17), (13, 25), 3)       # garde
        pygame.draw.line(sword, (150, 100, 60), (2, 28), (8, 22), 4)        # poignée
        return {"shuriken": shuriken, "sword": sword}

    # ------------------------------------------------------------------ partie
    @property
    def mode(self) -> dict:
        return DIFFICULTIES[self.difficulty]

    @property
    def best_score(self) -> int:
        return self.save["best_scores"][self.difficulty]

    def new_game(self) -> None:
        self.score = 0
        self.level_index = 0
        self.level = Level(1, LEVELS[0], self.difficulty)
        self.player = Player(self.level.player_start, self.mode["lives"], self.mode["invincibility"])
        self.new_record = False

    def start_game(self, difficulty: str) -> None:
        self.difficulty = difficulty
        self.game_mode = "adventure"
        self.new_game()
        self.state = PLAYING
        self.sound.stop_music()
        self.sound.play_music(self.level.background.theme)

    def start_duel(self, vs_cpu: bool, ai_level: str = "moyen") -> None:
        self.game_mode = "duel"
        self.duel_vs_cpu = vs_cpu
        self.difficulty = ai_level
        self.duel = Duel(vs_cpu, ai_level)
        self.state = DUEL
        self.sound.stop_music()
        self.sound.play_music("versus")

    def play_events(self, events: list[str]) -> None:
        """Joue les sons des événements de l'image, puis vide la liste."""
        for name in events:
            self.sound.play(name)
        events.clear()

    def load_next_level(self) -> None:
        self.level_index += 1
        self.level = Level(self.level_index + 1, LEVELS[self.level_index], self.difficulty)
        self.player.respawn(self.level.player_start)
        self.player.invincibility_timer = 0.0
        self.sound.play_music(self.level.background.theme)

    @property
    def is_last_level(self) -> bool:
        return self.level_index == len(LEVELS) - 1

    def end_game(self, state: str) -> None:
        self.state = state
        self.sound.stop_music()
        self.sound.play("victory" if state == VICTORY else "game_over")
        if self.score > self.best_score:
            self.save["best_scores"][self.difficulty] = self.score
            self.new_record = True
            write_save(self.save)
        self.end_menu.index = 0
        self.end_menu._refresh()

    def go_to_menu(self) -> None:
        self.state = MENU
        self.build_difficulty_menu()  # met à jour les records affichés
        self.sound.play_music("menu")

    def switch_weapon(self) -> None:
        weapon = self.player.switch_weapon()
        self.sound.play("weapon")
        self.level.popup(WEAPON_NAMES[weapon], (self.player.rect.centerx, self.player.rect.top - 14), (180, 220, 255))

    def toggle_setting(self, choice: str) -> None:
        """Bouton de l'écran Paramètres : change le réglage puis l'enregistre."""
        if choice == "hud":
            self.save["show_hud"] = not self.save["show_hud"]
        elif choice == "sound":
            self.save["sound_on"] = not self.save["sound_on"]
            self.sound.set_enabled(self.save["sound_on"])
            if self.save["sound_on"]:
                self.sound.play_music("menu")
        elif choice == "volume":
            index = (VOLUMES.index(self.save["volume"]) + 1) % len(VOLUMES)
            self.save["volume"] = VOLUMES[index]
            self.sound.set_volume(self.save["volume"])
        self.sound.play("click")
        write_save(self.save)
        self.build_settings_menu(self.settings_menu.index)

    # --------------------------------------------------------------- événements
    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:  # plein écran, n'importe quand
            self.toggle_fullscreen()
            return
        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE

        if self.state == MENU:
            if escape:
                self.running = False
            choice = self.main_menu.handle_event(event)
            if choice is not None:
                self.sound.play("click")
            if choice == "play":
                self.state = MODE_SELECT
            elif choice == "how_to_play":
                self.how_to_page = 0
                self.state = HOW_TO_PLAY
            elif choice == "settings":
                self.state = SETTINGS
            elif choice == "quit":
                self.running = False

        elif self.state == MODE_SELECT:
            choice = self.mode_menu.handle_event(event)
            if choice is not None:
                self.sound.play("click")
            if escape or choice == "back":
                self.state = MENU
            elif choice == "duel_2p":
                self.start_duel(vs_cpu=False)
            elif choice in ("adventure", "duel_cpu"):
                self.difficulty_purpose = "adventure" if choice == "adventure" else "duel"
                self.build_difficulty_menu()
                self.state = DIFFICULTY

        elif self.state == DIFFICULTY:
            choice = self.difficulty_menu.handle_event(event)
            if choice is not None:
                self.sound.play("click")
            if escape or choice == "back":
                self.state = MODE_SELECT
            elif choice in DIFFICULTIES:
                if self.difficulty_purpose == "duel":
                    self.start_duel(vs_cpu=True, ai_level=choice)
                else:
                    self.start_game(choice)

        elif self.state == HOW_TO_PLAY:
            choice = self.how_to_menu.handle_event(event)
            if choice is not None:
                self.sound.play("click")
            if escape or choice == "back":
                self.state = MENU
            elif choice == "page":
                self.how_to_page = 1 - self.how_to_page
                self.how_to_menu.button("page").text = "Page précédente" if self.how_to_page else "Page suivante"

        elif self.state == DUEL:
            self.handle_duel_event(event)

        elif self.state == SETTINGS:
            choice = self.settings_menu.handle_event(event)
            if choice == "fullscreen":
                self.sound.play("click")
                self.toggle_fullscreen()
            elif choice in ("hud", "sound", "volume"):
                self.toggle_setting(choice)
            elif escape or choice == "back":
                self.sound.play("click")
                self.state = MENU

        elif self.state == PLAYING:
            # Bouton « changer d'arme » en bas à gauche (clic gauche ou droit)
            if event.type == pygame.MOUSEBUTTONDOWN and WEAPON_BUTTON.collidepoint(event.pos):
                self.switch_weapon()
                return
            if event.type != pygame.KEYDOWN:
                return
            if event.key in (pygame.K_UP, pygame.K_w):
                kind = self.player.request_jump()
                if kind is not None:
                    self.sound.play(kind)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.player.drop_down()
            elif event.key in self.player.controls["left"]:   # A A (ou ← ←) : dash à gauche
                self.level.tap(self.player, -1)
            elif event.key in self.player.controls["right"]:  # D D (ou → →) : dash à droite
                self.level.tap(self.player, 1)
            elif event.key == pygame.K_SPACE:
                self.level.add_attack(self.player.attack())
            elif event.key in (pygame.K_e, pygame.K_q):
                self.switch_weapon()
            elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state = PAUSED
                self.pause_menu.index = 0
                self.pause_menu._refresh()

        elif self.state == PAUSED:
            choice = self.pause_menu.handle_event(event)
            if choice is not None:
                self.sound.play("click")
            if choice == "resume" or (event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE)):
                self.state = DUEL if self.game_mode == "duel" else PLAYING
            elif choice == "menu":
                self.go_to_menu()

        elif self.state == DUEL_OVER:
            choice = self.end_menu.handle_event(event)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                choice = "replay"
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_m, pygame.K_ESCAPE):
                choice = "menu"
            if choice is not None:
                self.sound.play("click")
            if choice == "replay":
                self.start_duel(self.duel_vs_cpu, self.difficulty)
            elif choice == "menu":
                self.go_to_menu()

        elif self.state == LEVEL_COMPLETE:
            if self.next_level_menu.handle_event(event) == "next":
                self.sound.play("click")
                self.load_next_level()
                self.state = PLAYING

        elif self.state in (GAME_OVER, VICTORY):
            choice = self.end_menu.handle_event(event)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                choice = "replay"
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_m, pygame.K_ESCAPE):
                choice = "menu"
            if choice is not None:
                self.sound.play("click")
            if choice == "replay":
                self.start_game(self.difficulty)
            elif choice == "menu":
                self.go_to_menu()

    def handle_duel_event(self, event: pygame.event.Event) -> None:
        duel = self.duel
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Boutons « changer d'arme » : joueur 1 à gauche, joueur 2 à droite (duel à deux)
            if WEAPON_BUTTON.collidepoint(event.pos):
                duel.switch_weapon(duel.fighters[0])
            elif WEAPON_BUTTON_P2.collidepoint(event.pos) and not self.duel_vs_cpu:
                duel.switch_weapon(duel.fighters[1])
            return
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_p, pygame.K_ESCAPE):
            self.state = PAUSED
            self.pause_menu.index = 0
            self.pause_menu._refresh()
            return
        duel.handle_key(event.key)

    # ------------------------------------------------------------- mise à jour
    def update(self, dt: float) -> None:
        self.time += dt
        self.sound.update(dt)  # fait avancer la musique
        if self.state in MENU_STATES:
            self.menu_background.update(dt)
            self.sound.play_music("menu")
            return
        if self.state == DUEL:
            self.update_duel(dt)
            return
        if self.state != PLAYING:
            return

        # Maintenir Espace attaque en continu (pratique avec le bonus d'énergie).
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            self.level.add_attack(self.player.attack())

        self.score += self.level.update(dt, keys, self.player)
        self.play_events(self.level.events)
        boss = self.level.boss
        self.sound.set_intense(boss is not None and boss.alive() and boss.active)

        if self.player.lives <= 0:
            self.end_game(GAME_OVER)
        elif self.level.completed:
            self.score += LEVEL_BONUS
            if self.is_last_level:
                self.end_game(VICTORY)
            else:
                self.state = LEVEL_COMPLETE
                self.sound.play("level_complete")

    def update_duel(self, dt: float) -> None:
        duel = self.duel
        duel.update(dt, pygame.key.get_pressed())
        self.play_events(duel.events)
        self.sound.set_tempo_scale(0.6 if duel.slow_motion else 1.0)  # la musique ralentit aussi
        if duel.phase == "match_over":
            self.state = DUEL_OVER
            self.sound.set_tempo_scale(1.0)
            self.sound.stop_music()
            self.end_menu.index = 0
            self.end_menu._refresh()

    # ---------------------------------------------------------------- affichage
    def draw(self) -> None:
        if self.state in MENU_STATES:
            self.draw_menu_background(with_ninja=self.state == MENU)
            {MENU: self.draw_main_menu, MODE_SELECT: self.draw_mode_select, DIFFICULTY: self.draw_difficulty,
             HOW_TO_PLAY: self.draw_how_to_play, SETTINGS: self.draw_settings}[self.state]()
            return
        if self.game_mode == "duel":
            self.draw_duel()
            return

        # Le niveau est dessiné sur une surface à part, puis collé avec un petit
        # décalage quand l'écran tremble (coup reçu, boss vaincu...).
        self.level.draw(self.world, self.player)
        self.screen.fill((0, 0, 0))
        self.screen.blit(self.world, self.level.shake_offset())
        if self.save["show_hud"]:
            self.draw_hud()
        self.draw_weapon_button(self.player, WEAPON_BUTTON, "E : changer")

        if self.state == PAUSED:
            self.draw_overlay("Pause", ACCENT_COLOR, [f"Mode {self.mode['label']}  ·  Score : {self.score}"], top=200)
            self.pause_menu.draw(self.screen, self.font, self.small_font)
        elif self.state == LEVEL_COMPLETE:
            next_data = LEVELS[self.level_index + 1]
            self.draw_overlay(
                f"Niveau {self.level.number} réussi !",
                SUCCESS_COLOR,
                [
                    f"Score : {self.score}   (bonus de niveau +{LEVEL_BONUS})",
                    f"Prochain niveau : {next_data['name']}",
                ],
            )
            self.next_level_menu.draw(self.screen, self.font, self.small_font)
        elif self.state == GAME_OVER:
            self.draw_overlay(
                "Game Over",
                DANGER_COLOR,
                [
                    f"Le ninja est tombé au niveau {self.level.number} : {self.level.name}",
                    f"Mode {self.mode['label']}   ·   Score : {self.score}   ·   Record : {self.best_score}",
                    "Nouveau record !" if self.new_record else "",
                ],
            )
            self.end_menu.draw(self.screen, self.font, self.small_font)
        elif self.state == VICTORY:
            self.draw_overlay(
                "Victoire !",
                ACCENT_COLOR,
                [
                    "Les parchemins secrets sont récupérés et le Shogun est vaincu.",
                    f"Mode {self.mode['label']}   ·   Score final : {self.score}   ·   Record : {self.best_score}",
                    "Nouveau record !" if self.new_record else "",
                ],
            )
            self.end_menu.draw(self.screen, self.font, self.small_font)

    def draw_duel(self) -> None:
        duel = self.duel
        duel.draw(self.world)
        self.screen.fill((0, 0, 0))
        self.screen.blit(self.world, duel.shake_offset())
        if self.save["show_hud"]:
            duel.draw_hud(self.screen)
        p1, p2 = duel.fighters
        self.draw_weapon_button(p1, WEAPON_BUTTON, "E : changer" if self.duel_vs_cpu else "E / clic")
        self.draw_weapon_button(p2, WEAPON_BUTTON_P2, "Ordinateur" if self.duel_vs_cpu else "Shift droit")
        duel.draw_banner(self.screen)

        if self.state == PAUSED:
            self.draw_overlay("Pause", ACCENT_COLOR, [f"Ronde {duel.round}  ·  {p1.name} {p1.wins} - {p2.wins} {p2.name}"], top=200)
            self.pause_menu.draw(self.screen, self.font, self.small_font)
        elif self.state == DUEL_OVER:
            winner = duel.winner
            loser = duel.other(winner)
            if self.duel_vs_cpu:
                title, color = ("Victoire !", ACCENT_COLOR) if winner is p1 else ("Défaite...", DANGER_COLOR)
            else:
                title, color = f"{winner.name} gagne !", ACCENT_COLOR
            if self.duel_vs_cpu:
                mode_text = f"Mode : contre l'ordinateur ({DIFFICULTIES[self.difficulty]['label']})"
            else:
                mode_text = "Mode : deux joueurs"
            self.draw_overlay(title, color, [
                f"{winner.name} a vaincu {loser.name} {winner.wins} fois en {duel.round} rondes",
                f"Score final : {p1.name} {p1.wins} - {p2.wins} {p2.name}",
                mode_text,
            ])
            self.end_menu.draw(self.screen, self.font, self.small_font)

    def draw_text(self, text: str, font: pygame.font.Font, color: tuple, center: tuple[int, int], shadow: bool = True) -> None:
        if shadow:
            back = font.render(text, True, (0, 0, 0))
            self.screen.blit(back, back.get_rect(center=(center[0] + 2, center[1] + 2)))
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=center))

    def draw_hud(self) -> None:
        bar = pygame.Surface((WIDTH, 44), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 140))
        self.screen.blit(bar, (0, 0))

        level_text = self.small_font.render(
            f"Niveau {self.level.number}/{len(LEVELS)} : {self.level.name}  ·  {self.mode['label']}", True, TEXT_COLOR
        )
        self.screen.blit(level_text, (12, 6))
        objective = self.small_font.render(self.level.objective, True, MUTED_TEXT_COLOR)
        self.screen.blit(objective, (12, 25))

        # Compteur de parchemins avec une petite icône
        pygame.draw.rect(self.screen, (240, 226, 186), (420, 14, 14, 16))
        pygame.draw.rect(self.screen, (160, 40, 40), (416, 12, 5, 20), border_radius=2)
        pygame.draw.rect(self.screen, (160, 40, 40), (433, 12, 5, 20), border_radius=2)
        scrolls = self.font.render(f"{self.level.scrolls_collected}/{self.level.total_scrolls}", True, ACCENT_COLOR)
        self.screen.blit(scrolls, (446, 12))

        score_text = self.font.render(f"Score : {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_text, (510, 12))

        for i in range(self.player.lives):
            self.draw_heart((WIDTH - 24 - i * 26, 22))

        # Barre d'énergie (bonus temporaire)
        if self.player.has_energy:
            ratio = self.player.energy_timer / ENERGY_DURATION
            pygame.draw.rect(self.screen, (30, 40, 60), (12, 50, 154, 10), border_radius=4)
            pygame.draw.rect(self.screen, ENERGY_COLOR, (14, 52, round(150 * ratio), 6), border_radius=3)
            label = self.small_font.render("Énergie", True, ENERGY_COLOR)
            self.screen.blit(label, (174, 46))

        # Barre de vie du boss
        boss = self.level.boss
        if boss is not None and boss.alive() and boss.active:
            width = 360
            x = (WIDTH - width) // 2
            name = self.small_font.render(f"{boss.name}{'  (enragé !)' if boss.enraged else ''}", True, TEXT_COLOR)
            self.screen.blit(name, name.get_rect(midbottom=(WIDTH // 2, 70)))
            pygame.draw.rect(self.screen, (20, 10, 16), (x - 3, 72, width + 6, 16), border_radius=4)
            pygame.draw.rect(self.screen, BOSS_BAR_COLOR, (x, 75, round(width * boss.hp / boss.max_hp), 10), border_radius=3)

    def draw_heart(self, center: tuple[int, int]) -> None:
        x, y = center
        pygame.draw.circle(self.screen, HEART_COLOR, (x - 5, y - 3), 6)
        pygame.draw.circle(self.screen, HEART_COLOR, (x + 5, y - 3), 6)
        pygame.draw.polygon(self.screen, HEART_COLOR, [(x - 11, y - 1), (x + 11, y - 1), (x, y + 10)])

    def draw_overlay(self, title: str, color: tuple, lines: list[str], top: int = HEIGHT // 2 - 110) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        self.screen.blit(overlay, (0, 0))
        self.draw_text(title, self.large_font, color, (WIDTH // 2, top))
        for i, line in enumerate(lines):
            line_color = ACCENT_COLOR if line == "Nouveau record !" else TEXT_COLOR
            self.draw_text(line, self.font, line_color, (WIDTH // 2, top + 70 + i * 38))

    # ------------------------------------------------------------ écrans de menu
    def draw_menu_background(self, with_ninja: bool) -> None:
        self.menu_background.draw(self.screen, int(self.time * 40))
        pygame.draw.rect(self.screen, (74, 54, 44), (0, 530, WIDTH, HEIGHT - 530))
        pygame.draw.rect(self.screen, (150, 110, 70), (0, 530, WIDTH, 10))
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 110 if with_ninja else 150))
        self.screen.blit(shade, (0, 0))
        if with_ninja:
            bob = round(math.sin(self.time * 3) * 4)
            self.screen.blit(self.menu_ninja, self.menu_ninja.get_rect(midbottom=(130, 530 + bob)))

    def draw_panel(self, rect: pygame.Rect) -> None:
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (16, 14, 30, 215), panel.get_rect(), border_radius=14)
        pygame.draw.rect(panel, (120, 110, 150, 255), panel.get_rect(), 2, border_radius=14)
        self.screen.blit(panel, rect)

    def draw_main_menu(self) -> None:
        self.draw_text("NINJA SHADOW", self.title_font, (214, 40, 52), (WIDTH // 2, 95))
        self.draw_text("Infiltre les trois bases ennemies et récupère les parchemins secrets",
                       self.small_font, TEXT_COLOR, (WIDTH // 2, 160))
        self.main_menu.draw(self.screen, self.font, self.small_font)
        self.draw_text("Souris : cliquer   ·   Clavier : W / S puis Entrée   ·   F11 : plein écran", self.small_font,
                       MUTED_TEXT_COLOR, (WIDTH // 2, 565))

    def draw_mode_select(self) -> None:
        self.draw_text("Choisis un mode", self.large_font, ACCENT_COLOR, (WIDTH // 2, 100))
        self.draw_text("Duel : 3 victoires pour gagner · le vaincu devient plus fort · un événement toutes les 30 s",
                       self.small_font, MUTED_TEXT_COLOR, (WIDTH // 2, 148))
        self.mode_menu.draw(self.screen, self.font, self.small_font)

    def draw_difficulty(self) -> None:
        if self.difficulty_purpose == "duel":
            self.draw_text("Force de l'adversaire", self.large_font, ACCENT_COLOR, (WIDTH // 2, 100))
            self.draw_text("Akai, le ninja rouge, est contrôlé par l'ordinateur",
                           self.small_font, MUTED_TEXT_COLOR, (WIDTH // 2, 148))
        else:
            self.draw_text("Choisis la difficulté", self.large_font, ACCENT_COLOR, (WIDTH // 2, 100))
            self.draw_text("Les niveaux changent selon le mode : ennemis, pièges, vitesse et vie du boss",
                           self.small_font, MUTED_TEXT_COLOR, (WIDTH // 2, 148))
        self.difficulty_menu.draw(self.screen, self.font, self.small_font)

    def draw_keycap(self, label: str, center: tuple[int, int], width: int = 46) -> None:
        rect = pygame.Rect(0, 0, width, 42)
        rect.center = center
        pygame.draw.rect(self.screen, (20, 20, 28), rect.move(0, 4), border_radius=7)
        pygame.draw.rect(self.screen, (226, 226, 236), rect, border_radius=7)
        pygame.draw.rect(self.screen, (150, 150, 170), rect, 2, border_radius=7)
        text = self.font.render(label, True, (30, 30, 40))
        self.screen.blit(text, text.get_rect(center=(rect.centerx, rect.centery - 1)))

    def draw_how_to_play(self) -> None:
        if self.how_to_page == 1:
            self.draw_how_to_play_duel()
            return
        self.draw_text("Comment jouer (1/2)", self.large_font, ACCENT_COLOR, (WIDTH // 2, 55))
        self.draw_panel(pygame.Rect(30, 95, WIDTH - 60, 410))

        # Touches W A S D disposées comme sur le clavier
        self.draw_keycap("W", (130, 145))
        self.draw_keycap("E", (180, 145))
        self.draw_keycap("A", (80, 195))
        self.draw_keycap("S", (130, 195))
        self.draw_keycap("D", (180, 195))
        self.draw_text("ou les flèches", self.small_font, MUTED_TEXT_COLOR, (130, 240))
        self.draw_keycap("Espace", (130, 290), 150)
        self.draw_keycap("P", (105, 345))
        self.draw_keycap("Échap", (175, 345), 76)

        controls = [
            ("W", "Sauter (2 fois : double saut avec salto)"),
            ("A / D", "Aller à gauche / à droite"),
            ("A A / D D", "Dash : appuie 2 fois vite (esquive)"),
            ("S", "Descendre d'une plateforme"),
            ("Espace", "Attaquer (maintenir = en continu)"),
            ("E", "Changer d'arme : shuriken / épée"),
            ("", "(ou clic sur le bouton en bas à gauche)"),
            ("P / Échap", "Pause"),
        ]
        for i, (key, action) in enumerate(controls):
            y = 112 + i * 34
            self.screen.blit(self.font.render(key, True, ACCENT_COLOR), (270, y))
            font, color = (self.font, TEXT_COLOR) if key else (self.small_font, MUTED_TEXT_COLOR)
            self.screen.blit(font.render(action, True, color), (390, y if key else y - 6))

        pygame.draw.line(self.screen, (120, 110, 150), (60, 390), (WIDTH - 60, 390), 1)
        self.draw_text("But : ramasse tous les parchemins pour ouvrir la porte, puis bats le Shogun au niveau 3.",
                       self.small_font, TEXT_COLOR, (WIDTH // 2, 410), shadow=False)
        items = [("Parchemin +10", 0), ("Pièce +5", 1), ("Cœur +1 vie", 2), ("Énergie", 3)]
        for i, (label, icon) in enumerate(items):
            x = 80 + i * 175
            image = self.item_icons[icon]
            self.screen.blit(image, image.get_rect(midleft=(x, 455)))
            self.screen.blit(self.small_font.render(label, True, MUTED_TEXT_COLOR), (x + 34, 447))
        self.draw_text("Épée : 3 dégâts  ·  Shuriken : 1 dégât  ·  Ennemi +25  ·  Boss +100  ·  Niveau +100",
                       self.small_font, MUTED_TEXT_COLOR, (WIDTH // 2, 487), shadow=False)
        self.how_to_menu.draw(self.screen, self.font, self.small_font)

    def draw_how_to_play_duel(self) -> None:
        self.draw_text("Duel et power-ups (2/2)", self.large_font, ACCENT_COLOR, (WIDTH // 2, 55))
        self.draw_panel(pygame.Rect(30, 95, WIDTH - 60, 420))
        rules = [
            "Duel 1v1 : le premier ninja qui bat l'autre 3 fois gagne.",
            "Après chaque défaite, le ninja vaincu devient plus fort :",
            "     +2 PV, +25 % de dégâts et +8 % de vitesse (étoiles au-dessus de sa tête).",
            "Toutes les 30 s, pendant 8 s : RALENTI ou SOL DE LAVE (reste sur les plateformes !)",
        ]
        for i, line in enumerate(rules):
            self.screen.blit(self.small_font.render(line, True, TEXT_COLOR), (55, 112 + i * 24))
        # Touches des deux joueurs
        pygame.draw.line(self.screen, (120, 110, 150), (55, 215), (WIDTH - 55, 215), 1)
        columns = [
            ("Joueur 1 (Kage)", ["W A S D : bouger, sauter", "A A / D D : dash", "Espace : attaquer",
                                 "E : changer d'arme"], 70),
            ("Joueur 2 (Akai)", ["Flèches : bouger, sauter", "2 fois gauche / droite : dash",
                                 "L ou Entrée : attaquer", "Shift droit : changer d'arme"], 420),
        ]
        for title, lines, x in columns:
            self.screen.blit(self.font.render(title, True, ACCENT_COLOR), (x, 222))
            for i, line in enumerate(lines):
                self.screen.blit(self.small_font.render(line, True, MUTED_TEXT_COLOR), (x, 250 + i * 20))
        # Power-ups
        pygame.draw.line(self.screen, (120, 110, 150), (55, 336), (WIDTH - 55, 336), 1)
        self.screen.blit(self.font.render("Power-ups (aventure et duel)", True, ACCENT_COLOR), (55, 344))
        powerups = [
            ("speed", "Vitesse x1,45 (8 s)"),
            ("shield", "Bouclier : bloque 1 coup"),
            ("rage", "Force : dégâts x2 (8 s)"),
            ("triple", "Triple shuriken (8 s)"),
        ]
        for i, (kind, text) in enumerate(powerups):
            x, y = 60 + (i % 2) * 360, 386 + (i // 2) * 40
            icon = self.powerup_icons[kind]
            self.screen.blit(icon, icon.get_rect(midleft=(x, y)))
            self.screen.blit(self.small_font.render(text, True, TEXT_COLOR), (x + 40, y - 8))
        self.draw_text("En duel, le cœur soigne 3 PV et l'orbe d'énergie accélère les attaques.",
                       self.small_font, MUTED_TEXT_COLOR, (WIDTH // 2, 485), shadow=False)
        self.how_to_menu.draw(self.screen, self.font, self.small_font)

    def draw_settings(self) -> None:
        self.draw_text("Paramètres", self.large_font, ACCENT_COLOR, (WIDTH // 2, 60))
        self.draw_panel(pygame.Rect(40, 120, WIDTH - 80, 335))
        rows = [
            (190, "HUD", "Tout ce qui est en haut de l'écran : niveau,", "objectif, parchemins, score, vies, boss"),
            (270, "Son", "Musique et effets sonores", ""),
            (340, "Volume", "Clique pour changer : 0, 25, 50, 75, 100 %", ""),
            (410, "Plein écran", "Ou touche F11, à tout moment", ""),
        ]
        for y, title, line1, line2 in rows:
            top = y - 32 if line2 else y - 20  # titre, puis une ou deux lignes d'explication
            self.screen.blit(self.font.render(title, True, TEXT_COLOR), (75, top))
            self.screen.blit(self.small_font.render(line1, True, MUTED_TEXT_COLOR), (75, top + 26))
            if line2:
                self.screen.blit(self.small_font.render(line2, True, MUTED_TEXT_COLOR), (75, top + 45))
        for y in (232, 305, 375):  # lignes de séparation
            pygame.draw.line(self.screen, (90, 84, 120), (70, y), (WIDTH - 70, y), 1)
        if not self.sound.available:
            self.draw_text("Aucune sortie audio détectée : le jeu reste muet.", self.small_font,
                           DANGER_COLOR, (WIDTH // 2, 478), shadow=False)
        self.settings_menu.draw(self.screen, self.font, self.small_font)

    def draw_weapon_button(self, ninja, rect: pygame.Rect, hint_text: str) -> None:
        """Bouton qui montre l'arme d'un ninja; un clic (ou la touche) la change."""
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (16, 14, 30, 220 if hovered else 180), panel.get_rect(), border_radius=10)
        border = ACCENT_COLOR if hovered else (120, 110, 150)
        pygame.draw.rect(panel, (*border, 255), panel.get_rect(), 2, border_radius=10)
        self.screen.blit(panel, rect)
        icon = self.weapon_icons[ninja.weapon]
        self.screen.blit(icon, icon.get_rect(center=(rect.left + 26, rect.centery)))
        name = self.small_font.render(WEAPON_NAMES[ninja.weapon], True, TEXT_COLOR)
        self.screen.blit(name, (rect.left + 48, rect.top + 8))
        hint = self.small_font.render(hint_text, True, MUTED_TEXT_COLOR)
        self.screen.blit(hint, (rect.left + 48, rect.top + 26))

    # ------------------------------------------------------------------ boucle
    def run(self) -> None:
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
            pygame.display.flip()
        pygame.quit()
