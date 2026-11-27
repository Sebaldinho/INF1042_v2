"""Affiche chaque matière et sa note en parcourant les paires du dictionnaire."""

notes = {"math": 78, "Français": 85, "science": 91}

for matiere, note in notes.items():
    print(f"Matière: {matiere} | Note: {note}")
