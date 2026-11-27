"""Crée le profil d'un élève avec des informations imbriquées."""

élève = {
    "nom": "Camille Martin",
    "age": 17,
    "programme": "Informatique",
    "contact": {
        "courriel": "camille.martin@example.com",
        "ville": "Montréal",
    },
}

print("Élève :", élève)
print("Courriel :", élève.get("contact", {}).get("courriel", "Non indiqué"))
print("Clés du profil :", élève.keys())
print("Valeurs du profil :", élève.values())
