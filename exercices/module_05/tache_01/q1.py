"""Hiérarchie de formes régulières et démonstration du polymorphisme."""

from math import pi, sqrt, tan


class Forme:
    """Classe de base des formes définies par une longueur positive."""

    def __init__(self, longueur: float) -> None:
        if longueur <= 0:
            raise ValueError("La longueur doit être positive.")
        self.longueur = longueur

    def aire(self) -> float:
        """Renvoie l'aire; à redéfinir dans chaque forme concrète."""
        raise NotImplementedError("Chaque forme doit calculer sa propre aire.")

    def perimetre(self) -> float:
        """Renvoie le périmètre; à redéfinir dans chaque forme concrète."""
        raise NotImplementedError("Chaque forme doit calculer son propre périmètre.")


class Cercle(Forme):
    """Le paramètre longueur représente le rayon."""

    def aire(self) -> float:
        return pi * self.longueur**2

    def perimetre(self) -> float:
        return 2 * pi * self.longueur


class Triangle(Forme):
    """Triangle équilatéral; longueur représente la longueur d'un côté."""

    def aire(self) -> float:
        return (sqrt(3) / 4) * self.longueur**2

    def perimetre(self) -> float:
        return 3 * self.longueur


class Rectangle(Forme):
    """Carré régulier; longueur représente la longueur d'un côté."""

    def aire(self) -> float:
        return self.longueur**2

    def perimetre(self) -> float:
        return 4 * self.longueur


class Pentagone(Forme):
    def aire(self) -> float:
        return (5 * self.longueur**2) / (4 * tan(pi / 5))

    def perimetre(self) -> float:
        return 5 * self.longueur


class Hexagone(Forme):
    def aire(self) -> float:
        return (3 * sqrt(3) / 2) * self.longueur**2

    def perimetre(self) -> float:
        return 6 * self.longueur


class Heptagone(Forme):
    def aire(self) -> float:
        return (7 * self.longueur**2) / (4 * tan(pi / 7))

    def perimetre(self) -> float:
        return 7 * self.longueur


class Octogone(Forme):
    def aire(self) -> float:
        return 2 * (1 + sqrt(2)) * self.longueur**2

    def perimetre(self) -> float:
        return 8 * self.longueur


if __name__ == "__main__":
    formes = [
        Cercle(3),
        Triangle(3),
        Rectangle(3),
        Pentagone(3),
        Hexagone(3),
        Heptagone(3),
        Octogone(3),
    ]

    for forme in formes:
        print(
            f"{type(forme).__name__} : "
            f"périmètre = {forme.perimetre():.2f}, "
            f"aire = {forme.aire():.2f}"
        )
