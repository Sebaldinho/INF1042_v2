"""Affiche la note de science à l'aide d'un accès sécurisé avec get."""

notes = {"math": 78, "Français": 85, "science": 91}

print("Note de science :", notes.get("science", "Aucune note"))
