"""Modifie le panier avec les méthodes natives de liste."""

panier = ["pomme", "banane", "orange", "banane"]

panier.insert(1, "kiwi")
panier.remove("banane")
dernier = panier.pop()

print("Panier :", panier)
print("Dernier élément retiré :", dernier)
