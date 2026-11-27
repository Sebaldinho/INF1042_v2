"""Utilise et dépaquette des tuples de produits."""

produit = ("Clavier", 49.99, 12)
print("Nom du produit :", produit[0])
print("Prix :", produit[1])
print("Quantité :", produit[2])

nom, prix, quantite = produit
print(f"Le produit {nom} coûte {prix:.2f} $ et il y en a {quantite} en stock.")

deuxieme_produit = ("Souris", 24.50, 8)
print("Deuxième produit :", deuxieme_produit)
