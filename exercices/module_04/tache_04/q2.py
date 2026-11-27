"""Filtre les valeurs positives en conservant leur ordre."""

L = [3, -1, 4, -2, 0, 5, -9]
positifs = []

for valeur in L:
    if valeur > 0:
        positifs.append(valeur)

print(positifs)
