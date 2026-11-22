"""Répartit les valeurs dans bas.txt et haut.txt selon leur intervalle."""

from pathlib import Path


DOSSIER = Path(__file__).parent
CHEMIN_VALEURS = DOSSIER / "valeurs.txt"

try:
    with open(CHEMIN_VALEURS, "r", encoding="utf-8") as fichier_entree:
        with open(DOSSIER / "bas.txt", "w", encoding="utf-8") as fichier_bas:
            with open(DOSSIER / "haut.txt", "w", encoding="utf-8") as fichier_haut:
                for ligne in fichier_entree:
                    valeur = int(ligne.strip())
                    if 0 <= valeur <= 49999:
                        fichier_bas.write(f"{valeur}\n")
                    elif 50000 <= valeur <= 100000:
                        fichier_haut.write(f"{valeur}\n")

    print("Les valeurs ont été réparties dans bas.txt et haut.txt.")
except FileNotFoundError:
    print("Le fichier valeurs.txt est introuvable. Exécutez q1.py d'abord.")
