"""Affiche les mots d'une phrase dans l'ordre inverse."""

phrase = "Le petit ordinateur triste oublia ses rêves et pleura dans le silence."
mots = phrase.split()
mots.reverse()

print(" ".join(mots))
