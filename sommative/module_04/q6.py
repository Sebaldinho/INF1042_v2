"""Analyse les achats et enregistre les résultats en CSV et en texte."""

from pathlib import Path

import pandas as pd


achats = [
    ("Liam", "Galaxy Battle", "PC", 59.99),
    ("Emma", "Speed Zone", "PlayStation", 49.99),
    ("Liam", "Pixel Quest", "Switch", 39.99),
    ("Noah", "Galaxy Battle", "PC", 59.99),
    ("Emma", "Sky Builder", "PC", 29.99),
    ("Olivia", "Speed Zone", "Xbox", 54.99),
    ("Liam", "Sky Builder", "PC", 29.99),
    ("Noah", "Pixel Quest", "Switch", 39.99),
]

colonnes = ["nom_client", "titre_jeu", "plateforme", "prix"]
table_achats = pd.DataFrame(achats, columns=colonnes)
dossier = Path(__file__).resolve().parent
chemin_csv = dossier / "achats.csv"
chemin_resume = dossier / "resume_achats.txt"

# Exporte puis recharge les données avec Pandas.
table_achats.to_csv(chemin_csv, index=False)
achats_charges = pd.read_csv(chemin_csv)

print("Achats :")
for nom_client, titre_jeu, plateforme, prix in achats:
    print(f"{nom_client} a acheté {titre_jeu} sur {plateforme} pour {prix:.2f} $.")

jeux_uniques = {titre_jeu for _, titre_jeu, _, _ in achats}
plateformes_uniques = {plateforme for _, _, plateforme, _ in achats}
depenses_clients = {}
achats_par_jeu = {}

for nom_client, titre_jeu, _, prix in achats:
    depenses_clients[nom_client] = depenses_clients.get(nom_client, 0) + prix
    achats_par_jeu[titre_jeu] = achats_par_jeu.get(titre_jeu, 0) + 1

total_depense = sum(prix for _, _, _, prix in achats)
depense_max = max(depenses_clients.values())
clients_plus_depensiers = [
    client for client, total in depenses_clients.items() if total == depense_max
]
nombre_achats_max = max(achats_par_jeu.values())
jeux_plus_achetes = [
    jeu for jeu, total in achats_par_jeu.items() if total == nombre_achats_max
]

print("\nTitres uniques :", jeux_uniques)
print("Plateformes uniques :", plateformes_uniques)
print(f"Total dépensé : {total_depense:.2f} $")
print("Dépenses par client :")
for client, total in depenses_clients.items():
    print(f"{client} : {total:.2f} $")
print("Client(s) ayant dépensé le plus :", ", ".join(clients_plus_depensiers))
print("Nombre d'achats par jeu :", achats_par_jeu)

achats_pc = table_achats.loc[table_achats["plateforme"] == "PC"]
print("\nAchats sur PC :")
print(achats_pc.to_string(index=False))

resume = (
    f"Nombre total d'achats : {len(achats_charges)}\n"
    f"Jeux uniques : {', '.join(sorted(jeux_uniques))}\n"
    f"Plateformes uniques : {', '.join(sorted(plateformes_uniques))}\n"
    f"Client(s) ayant dépensé le plus : {', '.join(clients_plus_depensiers)} "
    f"({depense_max:.2f} $)\n"
    f"Jeu(x) le(s) plus acheté(s) : {', '.join(jeux_plus_achetes)} "
    f"({nombre_achats_max} achat(s))\n"
)
print("\nRésumé final :\n" + resume)

with open(chemin_resume, "w", encoding="utf-8") as fichier_resume:
    fichier_resume.write(resume)

print(f"Données exportées dans {chemin_csv.name} et {chemin_resume.name}.")
