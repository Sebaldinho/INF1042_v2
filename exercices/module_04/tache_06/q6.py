"""Tire au hasard les noms, un par un, sans répétition."""

import random


eleves = {
    "Alexandre", "Lorenzo", "Yonas", "Sebastian", "Liam", "Joshua", "Ben",
    "Hansel", "Elisee", "Verlaine", "Miguel", "Roman", "Edwin", "Alexander",
}
eleves_restants = list(eleves)

while eleves_restants:
    index = random.randrange(len(eleves_restants))
    nom = eleves_restants.pop(index)
    print(nom)
