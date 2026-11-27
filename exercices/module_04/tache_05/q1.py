"""Calcule la distance d'un point à l'origine avec ses coordonnées en tuple."""

from math import sqrt


def deplacer_point(point, deplacement):
    """Retourne les nouvelles coordonnées sous la forme d'un tuple (x, y)."""
    x, y = point
    dx, dy = deplacement
    return x + dx, y + dy


point = (3, 4)
x, y = point
distance = sqrt(x**2 + y**2)

print(f"Distance de {point} à l'origine : {distance}")
print("Point déplacé de (2, -1) :", deplacer_point(point, (2, -1)))
