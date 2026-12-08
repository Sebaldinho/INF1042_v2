"""Question 1 — demander et valider un âge entier."""


def main() -> None:
    try:
        age = int(input("Quel âge avez-vous? "))
    except ValueError:
        print("Erreur : l'âge doit être un nombre entier.")
    else:
        print(f"Vous avez {age} ans.")


if __name__ == "__main__":
    main()
