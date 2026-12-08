"""Question 3 — simuler un retrait bancaire avec validation."""


def main() -> None:
    solde = 250.00

    try:
        montant = float(input("Quel montant voulez-vous retirer? "))

        if montant <= 0:
            raise ValueError("Erreur : le montant doit être positif.")
        if montant > solde:
            raise ValueError("Erreur : fonds insuffisants.")
    except ValueError as erreur:
        if str(erreur) in (
            "Erreur : le montant doit être positif.",
            "Erreur : fonds insuffisants.",
        ):
            print(erreur)
        else:
            print("Erreur : veuillez entrer un montant numérique.")
    else:
        solde -= montant
        print(f"Retrait accepté. Nouveau solde : {solde:.2f} $")
    finally:
        print("Fin de la transaction.")


if __name__ == "__main__":
    main()
