"""Crée deux ensembles aléatoires et montre leurs opérations."""

import random


ensemble_a = set(random.randint(1, 20) for _ in range(10))
ensemble_b = set(random.randint(1, 20) for _ in range(10))

print("A :", sorted(ensemble_a))
print("B :", sorted(ensemble_b))
print("Union (A ∪ B) :", sorted(ensemble_a | ensemble_b))
print("Intersection (A ∩ B) :", sorted(ensemble_a & ensemble_b))
print("Différence (A - B) :", sorted(ensemble_a - ensemble_b))
