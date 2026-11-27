"""Analyse les résultats du tournoi à partir de tuples de match."""

matchs = (
    ("Tigres", "Lynx", 25, 18),
    ("Aigles", "Panthères", 22, 25),
    ("Tigres", "Panthères", 25, 23),
    ("Lynx", "Aigles", 19, 25),
    ("Tigres", "Aigles", 21, 25),
    ("Lynx", "Panthères", 25, 20),
)

victoires = {}
defaites = {}
points = {}

for equipe1, equipe2, score1, score2 in matchs:
    for equipe in (equipe1, equipe2):
        victoires.setdefault(equipe, 0)
        defaites.setdefault(equipe, 0)
        points.setdefault(equipe, 0)

    points[equipe1] += score1
    points[equipe2] += score2

    if score1 > score2:
        gagnant, perdant = equipe1, equipe2
        score_gagnant, score_perdant = score1, score2
    else:
        gagnant, perdant = equipe2, equipe1
        score_gagnant, score_perdant = score2, score1

    victoires[gagnant] += 1
    defaites[perdant] += 1
    print(f"Les {gagnant} ont battu les {perdant} par {score_gagnant} à {score_perdant}.")

print("\nVictoires par équipe :")
for equipe, total in victoires.items():
    print(f"{equipe} : {total}")

max_victoires = max(victoires.values())
equipes_plus_victoires = [
    equipe for equipe, total in victoires.items() if total == max_victoires
]
print("Équipe(s) avec le plus de victoires :", ", ".join(equipes_plus_victoires))

print("\nPoints totaux par équipe :")
for equipe, total in points.items():
    print(f"{equipe} : {total}")

max_points = max(points.values())
equipes_plus_points = [equipe for equipe, total in points.items() if total == max_points]
print("Équipe(s) avec le plus de points :", ", ".join(equipes_plus_points))

print("\nBilan des équipes :")
for equipe in victoires:
    if victoires[equipe] > defaites[equipe]:
        bilan = "plus de victoires que de défaites"
    elif victoires[equipe] == defaites[equipe]:
        bilan = "autant de victoires que de défaites"
    else:
        bilan = "plus de défaites que de victoires"
    print(f"{equipe} : {bilan} ({victoires[equipe]} victoire(s), {defaites[equipe]} défaite(s))")
