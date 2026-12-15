"""Sons et musique de Ninja Shadow, générés par le code (aucun fichier audio).

Instruments japonais imités par calcul :
- koto et shamisen (cordes pincées) : algorithme de Karplus-Strong, qui imite une
  vraie corde qui vibre puis s'éteint (le shamisen est plus vif et « grésille »);
- shakuhachi (flûte en bambou) : le son glisse vers la note, avec du souffle et un vibrato;
- taiko : « don » (le centre du grand tambour), « ka » (le bord), « tsu » (petit
  tambour shime-daiko) et hyoshigi (claquettes en bois).

Les mélodies sont écrites à la main dans la gamme japonaise « In » (miyako-bushi)
et jouées par un séquenceur : chaque note est calculée une seule fois, puis jouée
au bon moment selon le tempo. Si l'ordinateur n'a pas de sortie audio, tout
devient silencieux sans planter.
"""

import math
import random
import threading
from array import array

import pygame

# Gamme japonaise « In » : demi-tons au-dessus de la tonique (ré)
IN_SCALE = [0, 1, 5, 7, 8]
BASE_FREQUENCY = 293.66  # ré 4


def note_frequency(degree: int) -> float:
    """Fréquence d'un degré de la gamme In : 0 = ré 4, 5 = ré 5, -5 = ré 3..."""
    octave, index = divmod(degree, len(IN_SCALE))
    return BASE_FREQUENCY * 2 ** ((IN_SCALE[index] + 12 * octave) / 12)


# ---------------------------------------------------------------- partitions
# Mélodie et accompagnement : un degré par croche, « . » = silence, « - » = tenir la note.
# Tambours : D = don (grave), k = ka (bord), t = tsu (petit tambour), h = hyoshigi, « . » = rien.
SONGS = {
    "menu": {
        "tempo": 104, "lead": "shamisen", "accomp": "koto",
        "melody": "3 . 3 4 3 . 2 . | 1 . 2 . 0 . . . | 3 . 3 4 5 . 4 . | 3 . . . 2 . . . "
                  "5 . 6 5 4 . 3 . | 4 . 3 . 2 . 1 . | 2 . 3 . 1 . 2 . | 0 . . . . . . .",
        "accomp_line": "-5 . . . 0 . . . | -4 . . . 0 . . . | -5 . . . 2 . . . | -3 . . . 0 . . . "
                       "-5 . . . 0 . . . | -4 . . . 1 . . . | -3 . . . -2 . . . | -5 . . . 0 . . .",
        "drums": "D . . k D . k . | D . t t D . k .",
    },
    "village": {
        "tempo": 84, "lead": "koto", "accomp": "koto",
        "melody": "3 . 4 . 3 . 2 . | 1 . 2 . 0 . . . | 2 . 3 . 4 . 5 . | 4 . 3 . 2 . . . "
                  "5 . 4 . 3 . 4 . | 3 . 2 . 1 . . . | 2 . 1 . 0 . -1 . | 0 . . . . . . .",
        "accomp_line": "-5 . 0 . -3 . 0 . | -4 . 0 . -3 . 0 . | -3 . 0 . 2 . 0 . | -2 . 0 . -3 . . . "
                       "-5 . 0 . -3 . 0 . | -4 . 0 . -4 . . . | -3 . 0 . -4 . 0 . | -5 . . . -5 . . .",
        "drums": "D . . . h . . . | . . . . h . h .",
    },
    "forest": {
        "tempo": 66, "lead": "shakuhachi", "accomp": "koto",
        "melody": "3 - - - 4 - 3 - | 2 - - - - - . . | 1 - 2 - 1 - 0 - | 0 - - - - - . . "
                  "5 - - - 4 - 3 - | 4 - - - 6 - 5 - | 3 - - - 2 - 1 - | 0 - - - - - - .",
        "accomp_line": "-5 . 0 . 3 . . . | -4 . 0 . 2 . . . | -3 . 0 . 1 . . . | -5 . 0 . 3 . . . "
                       "-5 . 0 . 3 . . . | -4 . 1 . 4 . . . | -3 . 0 . 2 . . . | -5 . 0 . . . . .",
        "drums": "D . . . . . . . | h . . . . . . .",
    },
    "castle": {
        "tempo": 138, "lead": "shamisen", "accomp": "koto",
        "melody": "0 0 3 0 4 3 0 . | 0 0 3 0 5 4 3 . | 2 2 1 2 4 2 1 0 | 1 . 0 . -1 . 0 . "
                  "5 . 4 . 3 . 4 5 | 6 . 5 . 4 3 2 . | 3 3 2 3 4 3 2 1 | 0 . . . 0 . . .",
        "accomp_line": "-5 . -5 . -5 . -5 . | -5 . -5 . -2 . -2 . | -3 . -3 . -3 . -3 . | -4 . -4 . -5 . -5 . "
                       "-5 . -5 . -5 . -5 . | -4 . -4 . -3 . -3 . | -3 . -3 . -2 . -2 . | -5 . . . -5 . . .",
        "drums": "D . k . D D k . | D . k t D . k k",
    },
    "versus": {
        "tempo": 150, "lead": "shamisen", "accomp": "shamisen",
        "melody": "5 . 5 4 5 . 3 . | 4 . 3 . 2 . 3 . | 5 . 5 4 5 . 7 . | 6 . 5 . 4 . . . "
                  "3 . 3 2 3 . 1 . | 2 . 1 . 0 . 1 . | 2 . 3 . 4 . 3 . | 5 . . . 5 . . .",
        "accomp_line": "0 . 0 . 0 . 0 . | -1 . -1 . -1 . -1 . | 0 . 0 . 0 . 0 . | 1 . 1 . -1 . -1 . "
                       "-2 . -2 . -2 . -2 . | -3 . -3 . -3 . -3 . | -2 . -2 . -1 . -1 . | 0 . 0 . 0 . 0 .",
        "drums": "D k D . D k t t | D k D D D k t k",
    },
}


def parse(line: str) -> list[str]:
    return [token for token in line.split() if token != "|"]


class Synth:
    """Fabrique des sons pygame à partir de calculs mathématiques."""

    def __init__(self, rate: int, channels: int) -> None:
        self.rate = rate
        self.channels = channels
        self.rng = random.Random(7)

    # ------------------------------------------------------------ ondes simples
    def wave(self, kind: str, phase: float) -> float:
        p = phase % 1.0
        if kind == "sine":
            return math.sin(2 * math.pi * p)
        if kind == "square":
            return 1.0 if p < 0.5 else -1.0
        if kind == "triangle":
            return 4 * abs(p - 0.5) - 1
        return self.rng.uniform(-1, 1)  # bruit

    def tone(self, duration: float, f0: float, f1: float | None = None, kind: str = "sine",
             volume: float = 0.5, attack: float = 0.005, decay: float = 2.0) -> list[float]:
        """Une note qui glisse de f0 à f1, avec une attaque et une décroissance."""
        f1 = f0 if f1 is None else f1
        n = max(1, int(self.rate * duration))
        attack_samples = max(1, int(self.rate * attack))
        samples, phase = [], 0.0
        for i in range(n):
            t = i / n
            phase += (f0 + (f1 - f0) * t) / self.rate
            envelope = min(1.0, i / attack_samples) * (1 - t) ** decay
            samples.append(self.wave(kind, phase) * envelope * volume)
        return samples

    # ------------------------------------------------------ instruments japonais
    def string(self, frequency: float, duration: float, decay: float, brightness: float,
               volume: float, buzz: float = 0.0) -> list[float]:
        """Corde pincée (Karplus-Strong) : un bruit court tourne dans une boucle qui l'adoucit.

        decay : plus proche de 1 = la corde vibre plus longtemps.
        brightness : 0,5 = son doux (koto), plus haut = son plus vif (shamisen).
        buzz : petit grésillement du shamisen (le « sawari »).
        """
        period = max(2, round(self.rate / frequency))
        ratio = (self.rate / period) / frequency  # corrige la justesse (période arrondie)
        buffer = [self.rng.uniform(-1, 1) for _ in range(period)]
        raw_length = int(self.rate * duration * ratio) + 2
        raw, index = [], 0
        for _ in range(raw_length):
            nxt = index + 1 if index + 1 < period else 0
            value = buffer[index]
            buffer[index] = decay * (brightness * value + (1 - brightness) * buffer[nxt])
            raw.append(value)
            index = nxt
        # Ré-échantillonnage pour obtenir exactement la bonne note
        n = int(self.rate * duration)
        fade = int(self.rate * 0.03)
        out = []
        for i in range(n):
            position = i * ratio
            j = int(position)
            v = raw[j] + (raw[j + 1] - raw[j]) * (position - j)
            if buzz:
                v += buzz * v * abs(v)
            if i > n - fade:
                v *= (n - i) / fade
            out.append(v * volume)
        return out

    def koto(self, frequency: float, duration: float = 1.2) -> list[float]:
        return self.string(frequency, duration, 0.996, 0.5, 0.42)

    def shamisen(self, frequency: float, duration: float = 0.55) -> list[float]:
        return self.string(frequency, duration, 0.990, 0.62, 0.38, buzz=0.35)

    def shakuhachi(self, frequency: float, duration: float) -> list[float]:
        """Flûte en bambou : monte vers la note (glissando), souffle, vibrato qui arrive peu à peu."""
        n = int(self.rate * duration)
        out, phase, noise = [], 0.0, 0.0
        for i in range(n):
            t = i / self.rate
            bend = 2 ** (-1.2 * max(0.0, 1 - t / 0.09) / 12)          # glisse depuis plus bas
            vibrato = 1 + 0.008 * min(1.0, t / 0.6) * math.sin(2 * math.pi * 5.2 * t)
            phase += frequency * bend * vibrato / self.rate
            noise = noise * 0.86 + self.rng.uniform(-1, 1) * 0.14        # souffle (bruit adouci)
            envelope = min(1.0, t / 0.07) * min(1.0, (n - i) / (self.rate * 0.12))
            s = math.sin(2 * math.pi * phase) + 0.25 * math.sin(4 * math.pi * phase) + 0.9 * noise
            out.append(s * envelope * 0.22)
        return out

    def taiko(self, volume: float = 0.75, pitch: float = 1.0, length: float = 0.5) -> list[float]:
        """« Don » : son grave qui descend, avec le choc de la baguette au début."""
        n = int(self.rate * length)
        out, phase = [], 0.0
        for i in range(n):
            t = i / self.rate
            phase += (52 + 80 * math.exp(-t * 20)) * pitch / self.rate
            hit = self.rng.uniform(-1, 1) * math.exp(-t * 70) * 0.5
            out.append((math.sin(2 * math.pi * phase) + hit) * math.exp(-t * 6.5 / pitch) * volume)
        return out

    def ka(self) -> list[float]:
        """« Ka » : la baguette frappe le bord du taiko (son sec en bois)."""
        return self.mix_at([(0, self.tone(0.05, 1150, 950, "triangle", 0.3, decay=3)),
                            (0, self.tone(0.03, 0, None, "noise", 0.25, decay=3))])

    def hyoshigi(self) -> list[float]:
        """Claquettes en bois : deux petits claquements très secs."""
        clack = self.mix_at([(0, self.tone(0.025, 2300, 2100, "square", 0.18, decay=4)),
                             (0, self.tone(0.02, 0, None, "noise", 0.3, decay=4))])
        return self.mix_at([(0, clack), (0.035, [v * 0.6 for v in clack])])

    # --------------------------------------------------------------- outils
    def mix_at(self, parts: list[tuple[float, list[float]]]) -> list[float]:
        """Mélange des sons : parts = [(moment de départ en secondes, échantillons), ...]."""
        length = max(int(start * self.rate) + len(samples) for start, samples in parts)
        out = [0.0] * length
        for start, samples in parts:
            offset = int(start * self.rate)
            for i, value in enumerate(samples):
                out[offset + i] += value
        return out

    def to_sound(self, samples: list[float]) -> pygame.mixer.Sound:
        data = array("h")
        for value in samples:
            v = int(max(-1.0, min(1.0, value)) * 32000)
            data.append(v)
            if self.channels == 2:
                data.append(v)
        return pygame.mixer.Sound(buffer=data.tobytes())


class Music:
    """Séquenceur : joue en boucle la mélodie, l'accompagnement et les tambours d'un morceau."""

    def __init__(self, synth: Synth, channels: list) -> None:
        self.synth = synth
        self.channels = channels      # canaux réservés à la musique
        self.cache: dict = {}         # notes déjà calculées
        self.theme = None
        self.song = None
        self.intense = False          # vrai pendant le combat contre le boss
        self.tempo_scale = 1.0        # < 1 pendant le ralenti du duel
        self.time = 0.0
        self.step = 0
        self.voice = 0
        self.volume = 0.5

    # ---------------------------------------------------------------- notes
    def note(self, instrument: str, degree: int, steps: int = 1, tempo: int = 100) -> pygame.mixer.Sound:
        key = (instrument, degree, steps if instrument == "shakuhachi" else 1)
        if key not in self.cache:
            f = note_frequency(degree)
            if instrument == "koto":
                samples = self.synth.koto(f)
            elif instrument == "shamisen":
                samples = self.synth.shamisen(f)
            else:  # shakuhachi : la durée dépend du nombre de croches tenues
                samples = self.synth.shakuhachi(f, steps * 60 / tempo / 2 + 0.15)
            self.cache[key] = self.synth.to_sound(samples)
        return self.cache[key]

    def drum(self, name: str) -> pygame.mixer.Sound:
        if name not in self.cache:
            samples = {
                "D": lambda: self.synth.taiko(),
                "t": lambda: self.synth.taiko(0.35, 3.2, 0.18),
                "k": self.synth.ka,
                "h": self.synth.hyoshigi,
            }[name]()
            self.cache[name] = self.synth.to_sound(samples)
        return self.cache[name]

    def prepare(self, theme: str) -> dict:
        """Lit la partition et calcule d'avance toutes les notes du morceau."""
        data = SONGS[theme]
        melody = parse(data["melody"])
        song = {
            "tempo": data["tempo"],
            "lead": data["lead"],
            "accomp": data["accomp"],
            "melody": melody,
            "accomp_line": parse(data["accomp_line"]),
            "drums": parse(data["drums"]),
        }
        # Longueur de chaque note tenue (« - ») pour la flûte
        lengths = []
        for i, token in enumerate(melody):
            length = 1
            while i + length < len(melody) and melody[i + length] == "-":
                length += 1
            lengths.append(length)
        song["lengths"] = lengths
        for token, length in zip(melody, lengths):
            if token not in (".", "-"):
                self.note(song["lead"], int(token), length, song["tempo"])
        for token in song["accomp_line"]:
            if token not in (".", "-"):
                self.note(song["accomp"], int(token))
        for token in song["drums"]:
            if token != ".":
                self.drum(token)
        return song

    # ------------------------------------------------------------- lecture
    def play(self, theme: str) -> None:
        if theme == self.theme:
            return
        self.stop()
        self.song = self.prepare(theme)
        self.theme = theme
        self.time = 0.0
        self.step = 0

    def stop(self) -> None:
        self.theme = None
        self.song = None
        self.intense = False
        for channel in self.channels:
            channel.stop()

    def _play_on(self, index: int, sound: pygame.mixer.Sound, volume: float) -> None:
        channel = self.channels[index]
        channel.set_volume(volume * self.volume)
        channel.play(sound)

    def update(self, dt: float) -> None:
        song = self.song
        if song is None:
            return
        tempo = song["tempo"] * (1.12 if self.intense else 1.0) * self.tempo_scale
        step_duration = 60 / tempo / 2  # une croche
        self.time += dt
        while self.time >= step_duration:
            self.time -= step_duration
            melody = song["melody"]
            i = self.step % len(melody)
            token = melody[i]
            if token not in (".", "-"):
                self.voice = 1 - self.voice  # deux canaux : les notes peuvent se chevaucher
                self._play_on(self.voice, self.note(song["lead"], int(token), song["lengths"][i], song["tempo"]), 0.85)
            accomp = song["accomp_line"][self.step % len(song["accomp_line"])]
            if accomp not in (".", "-"):
                self._play_on(2, self.note(song["accomp"], int(accomp)), 0.55)
            drum = song["drums"][self.step % len(song["drums"])]
            if self.intense and drum == "." and self.step % 2 == 0:
                drum = "t"  # combat du boss : petits tambours en plus
            if drum != ".":
                self._play_on(3 if drum in ("D", "t") else 4, self.drum(drum), 0.9)
            self.step += 1


class SoundManager:
    """Point d'accès unique au son : `play("jump")`, musique, volume, ON/OFF."""

    MUSIC_CHANNELS = 5

    def __init__(self, enabled: bool = True, volume: float = 0.75) -> None:
        self.enabled = enabled
        self.volume = volume
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.music = None
        init = pygame.mixer.get_init()
        if init is None:  # pas de carte son : le jeu reste muet
            self.available = False
            return
        self.available = True
        rate, _, channels = init
        pygame.mixer.set_num_channels(24)
        pygame.mixer.set_reserved(self.MUSIC_CHANNELS)
        self.synth = Synth(rate, channels)
        self.music = Music(self.synth, [pygame.mixer.Channel(i) for i in range(self.MUSIC_CHANNELS)])
        self._build_effects()
        self._apply_volume()
        # Calcule les autres morceaux en arrière-plan pour qu'ils soient prêts sans attendre
        threading.Thread(target=self._warm_up, daemon=True).start()

    def _warm_up(self) -> None:
        for theme in SONGS:
            try:
                self.music.prepare(theme)
            except Exception:  # ex. le jeu se ferme pendant le calcul : on arrête simplement
                return

    # ------------------------------------------------------------- effets
    def _build_effects(self) -> None:
        s = self.synth
        k = lambda d: note_frequency(d)  # noqa: E731
        jingle = lambda notes, step=0.11, length=0.7: s.mix_at(  # noqa: E731
            [(i * step, s.koto(k(d), length)) for i, d in enumerate(notes)])
        effects = {
            "jump": s.tone(0.12, 320, 620, "square", 0.16, decay=1.5),
            "double_jump": s.mix_at([(0, s.tone(0.14, 480, 980, "square", 0.12, decay=1.5)),
                                     (0.02, s.tone(0.3, 0, None, "noise", 0.16, attack=0.08, decay=1.5))]),
            "dash": s.mix_at([(0, s.tone(0.22, 0, None, "noise", 0.32, attack=0.01, decay=1.8)),
                              (0, s.tone(0.18, 700, 200, "sine", 0.14, decay=1.2))]),
            "shuriken": s.mix_at([(0, s.tone(0.12, 1800, 700, "noise", 0.25, decay=2)),
                                  (0, s.tone(0.1, 1400, 900, "sine", 0.15))]),
            "sword": s.mix_at([(0, s.tone(0.18, 0, None, "noise", 0.35, attack=0.03, decay=2.5)),
                               (0, s.tone(0.16, 900, 260, "sine", 0.18, decay=1.2))]),
            "deflect": s.mix_at([(0, s.tone(0.35, 1760, 1700, "sine", 0.3, decay=3)),
                                 (0, s.tone(0.3, 2640, 2600, "sine", 0.15, decay=3))]),
            "enemy_hit": s.mix_at([(0, s.tone(0.1, 260, 120, "square", 0.2, decay=1.5)), (0, s.ka())]),
            "enemy_kill": s.mix_at([(0, s.tone(0.3, 0, None, "noise", 0.28, decay=2)),
                                    (0, s.tone(0.25, 320, 70, "square", 0.2, decay=1.2))]),
            "boss_kill": s.mix_at([(0, s.taiko(0.9)), (0.25, s.taiko(0.9)),
                                   (0.5, jingle([0, 2, 3, 5, 7], 0.14, 1.2))]),
            "scroll": jingle([2, 3, 5], 0.07, 0.6),
            "coin": s.mix_at([(0, s.shamisen(k(7), 0.25)), (0.06, s.shamisen(k(10), 0.35))]),
            "heart": jingle([0, 2, 4, 5], 0.08, 0.7),
            "energy": s.mix_at([(0, s.tone(0.35, 300, 1200, "triangle", 0.22, decay=1)),
                                (0.1, s.tone(0.3, 600, 2000, "sine", 0.13, decay=1))]),
            "powerup": s.mix_at([(0, s.tone(0.3, 400, 1600, "triangle", 0.2, decay=1)),
                                 (0.05, jingle([5, 7, 10], 0.06, 0.6))]),
            "shield_block": s.mix_at([(0, s.tone(0.4, 900, 600, "sine", 0.3, decay=2)),
                                      (0, s.tone(0.35, 1350, 900, "sine", 0.15, decay=2))]),
            "hurt": s.mix_at([(0, s.tone(0.3, 240, 80, "square", 0.24, decay=1.2)),
                              (0, s.tone(0.15, 0, None, "noise", 0.2, decay=2))]),
            "door_open": jingle([0, 2, 4, 5], 0.1, 1.0),
            "checkpoint": jingle([4, 5], 0.09, 0.6),
            "arrow": s.tone(0.15, 2200, 900, "noise", 0.12, decay=2),
            "fireball": s.mix_at([(0, s.tone(0.4, 0, None, "noise", 0.22, attack=0.05, decay=1.5)),
                                  (0, s.tone(0.35, 180, 90, "triangle", 0.2, decay=1))]),
            "lava": s.mix_at([(0, s.tone(0.5, 0, None, "noise", 0.3, attack=0.01, decay=1.2)),
                              (0, s.tone(0.4, 140, 60, "triangle", 0.25, decay=1))]),
            "lava_warning": s.mix_at([(0, s.taiko(0.6, 0.8)), (0.3, s.taiko(0.6, 0.8)), (0.6, s.taiko(0.7, 0.7))]),
            "slowmo": s.mix_at([(0, s.tone(0.9, 900, 120, "sine", 0.25, attack=0.05, decay=1)),
                                (0, s.shakuhachi(k(3), 0.9))]),
            "countdown": s.mix_at([(0, s.ka()), (0, s.taiko(0.4, 1.6, 0.25))]),
            "fight": s.mix_at([(0, s.taiko(0.9)), (0.12, s.taiko(0.9)), (0.24, s.hyoshigi())]),
            "round_win": jingle([0, 3, 5, 7], 0.12, 1.0),
            "stronger": s.mix_at([(0, s.tone(0.5, 200, 800, "square", 0.12, decay=1)),
                                  (0.1, s.taiko(0.6, 1.3))]),
            "level_complete": jingle([0, 2, 3, 4, 5, 7], 0.12, 1.1),
            "victory": s.mix_at([(0, s.taiko()), (0.3, s.taiko()), (0.0, jingle([0, 2, 4, 5, 7, 9, 10], 0.15, 1.3))]),
            "game_over": s.mix_at([(0, s.shakuhachi(k(5), 0.4)), (0.4, s.shakuhachi(k(4), 0.4)),
                                   (0.8, s.shakuhachi(k(2), 0.4)), (1.2, s.shakuhachi(k(0), 1.0))]),
            "click": s.mix_at([(0, s.ka())]),
            "weapon": s.mix_at([(0, s.tone(0.08, 500, 1000, "triangle", 0.2)),
                                (0.06, s.tone(0.1, 1200, None, "sine", 0.15, decay=2))]),
        }
        self.sounds = {name: s.to_sound(samples) for name, samples in effects.items()}

    def _apply_volume(self) -> None:
        for sound in self.sounds.values():
            sound.set_volume(self.volume)
        if self.music is not None:
            self.music.volume = 0.5 * self.volume

    # ------------------------------------------------------------ interface
    def play(self, name: str) -> None:
        if self.available and self.enabled and self.volume > 0 and name in self.sounds:
            self.sounds[name].play()

    def play_music(self, theme: str) -> None:
        if self.available and self.enabled:
            self.music.play(theme)

    def stop_music(self) -> None:
        if self.available:
            self.music.stop()

    def set_intense(self, intense: bool) -> None:
        if self.available:
            self.music.intense = intense

    def set_tempo_scale(self, scale: float) -> None:
        if self.available:
            self.music.tempo_scale = scale

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if self.available and not enabled:
            pygame.mixer.stop()
            self.music.stop()

    def set_volume(self, volume: float) -> None:
        self.volume = volume
        if self.available:
            self._apply_volume()

    def update(self, dt: float) -> None:
        if self.available and self.enabled:
            self.music.update(dt)
