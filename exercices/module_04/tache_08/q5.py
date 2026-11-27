"""Calcule la moyenne, le maximum et le minimum des salaires par position."""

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
salaires_par_position = joueurs.groupby("position")["salary"].agg(
    moyenne="mean",
    maximum="max",
    minimum="min",
)
print(salaires_par_position)
