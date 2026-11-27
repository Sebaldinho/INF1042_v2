"""Crée le profil d'un élève avec un dictionnaire imbriqué."""

élève = {
    "nom": "Camille Martin",
    "age": 17,
    "programme": "Informatique",
    "contact": {
        "courriel": "camille.martin@example.com",
        "ville": "Montréal",
    },
}

print("Profil :", élève)
print("Courriel :", élève.get("contact", {}).get("courriel", "Non indiqué"))
print("Clés :", élève.keys())
print("Valeurs :", élève.values())
