"""Calcule la somme de chaque ligne de la grille."""

grille = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
sommes = []

for ligne in grille:
    somme_ligne = 0
    for valeur in ligne:
        somme_ligne += valeur
    sommes.append(somme_ligne)

print(sommes)
