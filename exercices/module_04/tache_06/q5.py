"""Compare les membres de deux groupes d'élèves."""

eleves_A = {"Mia", "Noah", "Liam", "Zoe"}
eleves_B = {"Zoe", "Emma", "Liam", "Olivier"}

groupe_A_seulement = eleves_A - eleves_B
eleves_dans_les_deux = eleves_A & eleves_B
difference_symetrique = eleves_A ^ eleves_B

print("Dans le groupe A seulement :", groupe_A_seulement)
print("Présents dans les deux groupes :", eleves_dans_les_deux)
print("Différence symétrique (présents dans un seul groupe) :", difference_symetrique)
