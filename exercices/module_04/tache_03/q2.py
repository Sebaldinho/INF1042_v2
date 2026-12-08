"""Calcule la distance entre un point et l'origine avec Pythagore."""

from math import hypot


def distance_a_origine(point: tuple[float, float]) -> float:
    """Reçoit (x, y) et renvoie sqrt(x² + y²)."""
    x, y = point
    return hypot(x, y)


if __name__ == "__main__":
    point = (3, 4)
    print(f"Distance de {point} à (0, 0) : {distance_a_origine(point)}")
