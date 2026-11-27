"""Affiche la note de science en utilisant get pour un accès sécurisé."""

notes = {"math": 78, "Français": 85, "science": 91}

print("Note de science :", notes.get("science", "Aucune note"))
