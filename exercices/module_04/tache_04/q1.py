"""Calcule la moyenne et la valeur la plus fréquente d'une liste de notes."""

notes = [12, 15, 9, 18, 15, 12]

moyenne = sum(notes) / len(notes)
valeur_frequente = notes[0]
frequence_max = 0

# On compte les occurrences sans utiliser set.
for note in notes:
    frequence = 0
    for autre_note in notes:
        if autre_note == note:
            frequence += 1
    if frequence > frequence_max:
        valeur_frequente = note
        frequence_max = frequence

print("Moyenne :", moyenne)
print("Valeur la plus fréquente :", valeur_frequente)
