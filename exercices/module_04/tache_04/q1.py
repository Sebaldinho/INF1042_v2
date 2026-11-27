"""Calcule la moyenne et trouve toutes les notes les plus fréquentes."""

notes = [12, 15, 9, 18, 15, 12]
moyenne = sum(notes) / len(notes)

frequence_max = 0
notes_les_plus_frequentes = []
for note in notes:
    frequence = 0
    for autre_note in notes:
        if autre_note == note:
            frequence += 1

    if frequence > frequence_max:
        frequence_max = frequence
        notes_les_plus_frequentes = [note]
    elif frequence == frequence_max and note not in notes_les_plus_frequentes:
        notes_les_plus_frequentes.append(note)

print("Moyenne :", moyenne)
print("Note(s) la/les plus fréquente(s) :", notes_les_plus_frequentes)
