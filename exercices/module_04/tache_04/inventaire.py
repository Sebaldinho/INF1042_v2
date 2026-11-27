"""Menu interactif pour ajouter, supprimer et trier des articles."""

inventaire = []

while True:
    print("\n1. Ajouter un article")
    print("2. Supprimer un article")
    print("3. Trier l'inventaire")
    print("4. Afficher l'inventaire")
    print("5. Quitter")
    choix = input("Choisissez une option : ").strip()

    if choix == "1":
        article = input("Article à ajouter : ").strip()
        if article:
            inventaire.append(article)
            print(f"{article} a été ajouté.")
        else:
            print("Le nom de l'article ne peut pas être vide.")
    elif choix == "2":
        article = input("Article à supprimer : ").strip()
        if article in inventaire:
            inventaire.remove(article)
            print(f"{article} a été supprimé.")
        else:
            print("Cet article n'est pas dans l'inventaire.")
    elif choix == "3":
        inventaire.sort()
        print("L'inventaire a été trié.")
    elif choix == "4":
        print("Inventaire :", inventaire)
    elif choix == "5":
        break
    else:
        print("Choix invalide.")
