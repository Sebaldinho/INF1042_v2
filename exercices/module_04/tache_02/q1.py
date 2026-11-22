"""Génère 1 000 valeurs aléatoires dans valeurs.txt."""

import random
from pathlib import Path


DOSSIER = Path(__file__).parent
CHEMIN_VALEURS = DOSSIER / "valeurs.txt"

with open(CHEMIN_VALEURS, "w", encoding="utf-8") as fichier:
    for _ in range(1000):
        fichier.write(f"{random.randint(0, 100000)}\n")

print(f"Les valeurs ont été écrites dans {CHEMIN_VALEURS.name}.")
