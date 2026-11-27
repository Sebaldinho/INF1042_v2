"""Résume la participation des élèves aux activités du club."""

eleves = [
    {
        "nom": "Ava",
        "niveau": 12,
        "activites": ["programmation", "robotique", "mathématiques"],
    },
    {
        "nom": "Liam",
        "niveau": 11,
        "activites": ["robotique", "échecs"],
    },
    {
        "nom": "Mia",
        "niveau": 12,
        "activites": ["programmation", "mathématiques", "robotique", "débat"],
    },
    {
        "nom": "Noah",
        "niveau": 10,
        "activites": ["échecs", "musique"],
    },
]

print("Noms des élèves :")
for eleve in eleves:
    print(eleve["nom"])

eleves_niveau_12 = [eleve["nom"] for eleve in eleves if eleve["niveau"] == 12]
print("\nÉlèves de 12e année :", ", ".join(eleves_niveau_12))

activites_uniques = set()
for eleve in eleves:
    activites_uniques.update(eleve["activites"])
print("Activités uniques :", activites_uniques)

nombre_activites_max = max(len(eleve["activites"]) for eleve in eleves)
eleves_plus_actifs = [
    eleve["nom"]
    for eleve in eleves
    if len(eleve["activites"]) == nombre_activites_max
]
print("Élève(s) participant au plus d'activités :", ", ".join(eleves_plus_actifs))

participants_robotique = sum(
    "robotique" in eleve["activites"] for eleve in eleves
)
print("Élèves en robotique :", participants_robotique)
