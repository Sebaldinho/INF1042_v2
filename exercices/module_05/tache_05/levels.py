"""Données des trois niveaux de Ninja Shadow : chaque niveau est un dictionnaire.

Rappels pour concevoir un niveau atteignable (sans le double saut) :
- un saut monte d'environ 130 px : une plateforme doit être à 110 px ou moins
  au-dessus de la surface de départ;
- un saut couvre environ 210 px à l'horizontale : un trou doit faire 160 px ou moins
  (les trous plus grands ont une plateforme mobile).

Formats :
- "ground"           : (x, largeur)                      sol à GROUND_Y
- "platforms"        : (x, y du dessus, largeur)
- "moving_platforms" : (x, y, largeur, min, max, vitesse, axe "x" ou "y")
- "spikes"           : (x, y du bas, largeur)            pièges
- "guards"           : (x_min, x_max, y du bas, vitesse)
- "flyers"           : (x_min, x_max, y du centre, vitesse, amplitude)
- "archers"          : (x du centre, y du bas, délai entre deux flèches)
- "boss"             : (x_min, x_max) ou None
- "scrolls", "coins", "hearts", "energy" : (x, y) du centre de l'objet
- "powerups"         : (type, (x, y)) avec type = "speed", "shield", "rage" ou "triple"
- "lanterns"         : x des points de contrôle (posés au sol)
- "door"             : x du centre de la porte de sortie (posée au sol)
- "extras"           : éléments AJOUTÉS selon la difficulté choisie (mêmes formats).
                       « difficile » reçoit aussi les ajouts de « moyen ».

La difficulté change aussi la vitesse des ennemis, le rythme des archers et du boss,
la vitesse des plateformes mobiles, les vies et la vie du boss (voir DIFFICULTIES
dans settings.py).
"""

from settings import GROUND_Y

G = GROUND_Y

LEVELS = [
    # ------------------------------------------------------------- niveau 1
    {
        "name": "Le village japonais",
        "difficulty": "Facile",
        "theme": "village",
        "width": 1600,
        "player_start": (60, G),
        "ground": [(0, 1600)],
        "platforms": [
            (200, 440, 140), (420, 350, 140), (660, 440, 120),
            (900, 430, 150), (1110, 340, 140), (1340, 440, 140),
        ],
        "moving_platforms": [],
        "spikes": [],
        "guards": [(520, 860, G, 70), (1000, 1320, G, 80)],
        "flyers": [],
        "archers": [],
        "boss": None,
        "scrolls": [(270, 410), (490, 320), (975, 400), (1180, 310), (1410, 410)],
        "coins": [(120, 505), (720, 410), (760, 505), (1250, 505), (1500, 505)],
        "hearts": [],
        "energy": [(580, 505)],
        "powerups": [("speed", (450, 505)), ("triple", (1450, 410))],
        "lanterns": [800],
        "door": 1550,
        "extras": {
            "facile": {"hearts": [(300, 505)]},
            "moyen": {
                "flyers": [(600, 1300, 250, 90, 35)],
                "spikes": [(360, G, 42)],
            },
            "difficile": {
                "guards": [(905, 1045, 430, 60)],          # garde sur un toit
                "archers": [(1230, 340, 2.6)],
                "spikes": [(1460, G, 42)],                 # juste avant la porte
            },
        },
    },
    # ------------------------------------------------------------- niveau 2
    {
        "name": "La forêt interdite",
        "difficulty": "Moyen",
        "theme": "forest",
        "width": 2000,
        "player_start": (60, G),
        "ground": [(0, 420), (560, 360), (1060, 260), (1560, 440)],
        "platforms": [
            (170, 430, 130), (370, 340, 120), (640, 430, 110), (790, 330, 140),
            (1080, 430, 100), (1230, 330, 120), (1820, 300, 150),
        ],
        "moving_platforms": [
            (1330, 470, 110, 1320, 1560, 90, "x"),   # traverse le grand trou
            (1660, 470, 100, 300, 470, 70, "y"),     # ascenseur vers le parchemin caché
        ],
        "spikes": [(240, G, 70), (1120, G, 84)],
        "guards": [(580, 910, G, 90), (1790, 1990, G, 100)],
        "flyers": [(1000, 1500, 230, 110, 40)],
        "archers": [(870, 330, 2.4)],
        "boss": None,
        "scrolls": [(235, 400), (430, 310), (815, 300), (1290, 300), (1440, 430), (1895, 270)],
        "coins": [(100, 505), (700, 505), (760, 505), (1650, 505)],
        "hearts": [(1160, 400)],
        "energy": [(695, 400)],
        "powerups": [("rage", (340, 505)), ("shield", (1245, 300))],
        "lanterns": [600, 1100, 1600],
        "door": 1950,
        "extras": {
            "facile": {"hearts": [(650, 505)]},
            "moyen": {
                "flyers": [(300, 800, 200, 100, 35)],
                "spikes": [(1690, G, 56)],                 # sous l'ascenseur
            },
            "difficile": {
                "guards": [(372, 488, 340, 70)],           # garde sur une plateforme de bambou
                "archers": [(1945, 300, 2.0)],             # archer près du parchemin caché
                "flyers": [(1500, 1950, 200, 130, 40)],
            },
        },
    },
    # ------------------------------------------------------------- niveau 3
    {
        "name": "Le château ennemi",
        "difficulty": "Difficile",
        "theme": "castle",
        "width": 2400,
        "player_start": (60, G),
        "ground": [(0, 380), (520, 300), (1060, 200), (1500, 900)],
        "platforms": [
            (150, 420, 110), (300, 330, 110), (560, 430, 100), (690, 330, 130),
            (1880, 420, 120), (2130, 420, 120), (2005, 320, 120),   # arène du boss
        ],
        "moving_platforms": [
            (840, 470, 100, 820, 1060, 110, "x"),
            (1330, 470, 110, 300, 470, 80, "y"),
        ],
        "spikes": [(190, G, 56), (1110, G, 98), (1700, G, 56)],
        "guards": [(530, 810, G, 120), (1510, 1690, G, 130)],
        "flyers": [(900, 1450, 250, 130, 45), (1500, 1950, 220, 140, 40)],
        "archers": [(755, 330, 2.0)],
        "boss": (1800, 2340),
        "scrolls": [(205, 390), (355, 300), (610, 400), (1160, 440), (1385, 260), (2065, 290)],
        "coins": [(100, 505), (660, 505), (720, 505), (1240, 505), (1600, 505)],
        "hearts": [(1940, 390)],
        "energy": [(1790, 505), (2190, 390)],
        "powerups": [("shield", (1660, 505)), ("rage", (1555, 505)), ("triple", (1900, 390))],
        "lanterns": [600, 1080, 1540],
        "door": 2368,
        "extras": {
            "facile": {"hearts": [(320, 505)]},
            "moyen": {
                "flyers": [(100, 600, 230, 100, 35)],
                "archers": [(392, 330, 2.4)],
            },
            "difficile": {
                "guards": [(562, 658, 430, 60)],
                "archers": [(2110, 320, 1.8)],             # archer dans l'arène du boss
                "flyers": [(1900, 2350, 200, 150, 40)],
            },
        },
    },
]
