"""Met à jour un inventaire et affiche les quantités en stock."""

inventaire = {
    "stylos": 24,
    "cahiers": 15,
    "gommes": 10,
}

print("Quantité de cahiers :", inventaire.get("cahiers", 0))
inventaire["marqueurs"] = 18
inventaire["stylos"] = 30
del inventaire["gommes"]

print("\nInventaire mis à jour :")
for produit, quantite in inventaire.items():
    print(f"{produit} : {quantite}")

print("Total d'articles en stock :", sum(inventaire.values()))
