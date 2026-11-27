"""Manipule une liste de notes et en calcule les statistiques."""

notes = [78, 85, 92, 67, 85, 74]

print("Notes initiales :", notes)
print("Première note :", notes[0])
print("Dernière note :", notes[-1])

notes.append(88)
notes.remove(85)

print("Notes mises à jour :", notes)
print("Total :", sum(notes))
print("Moyenne :", sum(notes) / len(notes))
print("Note la plus élevée :", max(notes))
print("Note la plus basse :", min(notes))
