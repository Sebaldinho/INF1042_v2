"""Affiche les dix salaires les plus élevés avec le nom de l'équipe."""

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
dix_salaires = joueurs.nlargest(10, "salary")[["Team", "salary"]]
print(dix_salaires)
