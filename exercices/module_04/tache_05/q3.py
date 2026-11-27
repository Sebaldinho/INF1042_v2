"""Modifie une valeur en convertissant le tuple en liste puis en tuple."""

valeurs = (53, 23, 56, 74, 85, 22, 34)
valeurs_modifiables = list(valeurs)
valeurs_modifiables[0] = 100
valeurs = tuple(valeurs_modifiables)

print("Nouveau tuple :", valeurs)
