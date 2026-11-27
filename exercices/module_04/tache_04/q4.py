"""Insère et retire des éléments du panier."""

panier = ["pomme", "banane", "orange", "banane"]
panier.insert(1, "kiwi")

if "banane" in panier:
    panier.remove("banane")

dernier = panier.pop()

print("Panier :", panier)
print("Dernier élément retiré :", dernier)
