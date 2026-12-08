"""Crée 100 nombres aléatoires, retire les doublons, puis trie la liste."""

import random


valeurs = [random.randint(1, 20) for _ in range(100)]
valeurs_uniques_triees = sorted(set(valeurs))

print("Liste originale (100 éléments) :", valeurs)
print("Liste sans doublons, triée :", valeurs_uniques_triees)
