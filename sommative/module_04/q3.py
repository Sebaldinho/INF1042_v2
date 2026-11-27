"""Compare les instruments présents dans deux listes de lecture."""

liste_a = ["Batterie", "Basse", "Piano", "Basse", "Guitare", "Batterie"]
liste_b = ["Piano", "Voix", "Guitare", "Synthé", "Piano"]

instruments_a = set(liste_a)
instruments_b = set(liste_b)

print("Instruments uniques de la liste A :", instruments_a)
print("Instruments uniques de la liste B :", instruments_b)
print("Présents dans les deux listes :", instruments_a & instruments_b)
print("Présents dans une seule liste :", instruments_a ^ instruments_b)
print("Tous les instruments uniques :", instruments_a | instruments_b)
