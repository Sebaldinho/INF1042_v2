"""Question 2 — calculer la moyenne de deux notes valides sur 100."""


def main() -> None:
    try:
        note1 = float(input("Entrez la première note sur 100 : "))
        note2 = float(input("Entrez la deuxième note sur 100 : "))

        if not 0 <= note1 <= 100 or not 0 <= note2 <= 100:
            raise ValueError("Erreur : la note doit être entre 0 et 100.")
    except ValueError as erreur:
        if str(erreur) == "Erreur : la note doit être entre 0 et 100.":
            print(erreur)
        else:
            print("Erreur : veuillez entrer des notes numériques.")
    else:
        moyenne = (note1 + note2) / 2
        print(f"Moyenne : {moyenne:.2f}/100")
    finally:
        print("Fin du programme.")


if __name__ == "__main__":
    main()
