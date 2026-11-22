"""Calcule les statistiques des valeurs générées par q1.py."""

from pathlib import Path


CHEMIN_VALEURS = Path(__file__).parent / "valeurs.txt"

try:
    with open(CHEMIN_VALEURS, "r", encoding="utf-8") as fichier:
        valeurs = [int(ligne.strip()) for ligne in fichier if ligne.strip()]

    if valeurs:
        print("Valeur minimale :", min(valeurs))
        print("Valeur maximale :", max(valeurs))
        print("Moyenne :", sum(valeurs) / len(valeurs))
    else:
        print("Le fichier ne contient aucune valeur.")
except FileNotFoundError:
    print("Le fichier valeurs.txt est introuvable. Exécutez q1.py d'abord.")
