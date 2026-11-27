"""Exporte les joueurs dont la moyenne est inférieure à cinq points par match."""

from pathlib import Path

import pandas as pd


DOSSIER = Path(__file__).resolve().parent
CHEMIN_CSV = (
    DOSSIER.parents[2]
    / "exemples"
    / "module_4"
    / "08_csv_pandas"
    / "basket.csv"
)
CHEMIN_SORTIE = DOSSIER / "low_scorers.csv"

joueurs = pd.read_csv(CHEMIN_CSV)
petits_marqueurs = joueurs.loc[joueurs["ppg"] < 5]
petits_marqueurs.to_csv(CHEMIN_SORTIE, index=False)

print(f"{len(petits_marqueurs)} joueurs exportés dans {CHEMIN_SORTIE.name}.")
