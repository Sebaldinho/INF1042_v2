"""Affiche les cinq joueurs dont chaque point coûte le plus cher."""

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

# Les lignes sans salaire ou sans point ne permettent pas de calculer un ratio utile.
joueurs_admissibles = joueurs.loc[
    (joueurs["salary"] > 0) & (joueurs["total points"] > 0)
].copy()
joueurs_admissibles["points par dollar"] = (
    joueurs_admissibles["total points"] / joueurs_admissibles["salary"]
)
joueurs_admissibles["coût par point"] = (
    joueurs_admissibles["salary"] / joueurs_admissibles["total points"]
)

# Le plus grand coût par point correspond au plus petit nombre de points par dollar.
cinq_plus_couteux = joueurs_admissibles.nsmallest(5, "points par dollar")
colonnes = ["Player", "Team", "total points", "salary", "coût par point"]
print(cinq_plus_couteux[colonnes])
