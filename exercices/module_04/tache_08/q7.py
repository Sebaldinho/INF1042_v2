"""Trouve les cinq joueurs dont le salaire par point marqué est le plus élevé."""

from pathlib import Path

import pandas as pd


CHEMIN_CSV = (
    Path(__file__).resolve().parents[3]
    / "exemples"
    / "module_4"
    / "08_csv_pandas"
    / "basket.csv"
)

joueurs = pd.read_csv(CHEMIN_CSV)
joueurs["total points"] = joueurs["ppg"] * joueurs["games played"]

# Écarte les joueurs sans point marqué pour éviter une division par zéro.
joueurs_avec_points = joueurs.loc[joueurs["total points"] > 0].copy()
joueurs_avec_points["coût par point"] = (
    joueurs_avec_points["salary"] / joueurs_avec_points["total points"]
)
joueurs_les_plus_couteux = joueurs_avec_points.nlargest(5, "coût par point")

colonnes = ["Player", "Team", "total points", "salary", "coût par point"]
print(joueurs_les_plus_couteux[colonnes])
