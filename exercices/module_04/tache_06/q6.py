"""Choisit les noms au hasard, une seule fois chacun."""

import random


eleves = {
    "Alexandre", "Lorenzo", "Yonas", "Sebastian", "Liam", "Joshua", "Ben",
    "Hansel", "Elisee", "Verlaine", "Miguel", "Roman", "Edwin", "Alexander",
}
eleves_restants = list(eleves)

while eleves_restants:
    nom = random.choice(eleves_restants)
    eleves_restants.remove(nom)
    print(nom)
