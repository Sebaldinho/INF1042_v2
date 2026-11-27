"""Compte les joueurs de chaque position."""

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
positions = ["PG", "SG", "SF", "PF", "C"]
nombre_par_position = joueurs["position"].value_counts().reindex(positions, fill_value=0)

print(nombre_par_position)
