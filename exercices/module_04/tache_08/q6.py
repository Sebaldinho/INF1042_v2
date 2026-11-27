"""Compte les joueurs de chaque pays pour chaque équipe."""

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
joueurs_par_equipe_et_pays = joueurs.groupby(["Team", "country"]).size().unstack(fill_value=0)

print(joueurs_par_equipe_et_pays)
