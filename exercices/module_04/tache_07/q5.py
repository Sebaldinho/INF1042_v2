"""Compte le nombre d'occurrences de chaque mot de la liste."""

mots = ["chat", "chien", "chat", "oiseau", "chien", "chat"]
compte = {}

for mot in mots:
    compte[mot] = compte.get(mot, 0) + 1

print(compte)
