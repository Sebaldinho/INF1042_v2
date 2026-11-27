"""Compare les élèves inscrits dans deux groupes."""

eleves_A = {"Mia", "Noah", "Liam", "Zoe"}
eleves_B = {"Zoe", "Emma", "Liam", "Olivier"}

groupe_A_seulement = eleves_A - eleves_B
eleves_communs = eleves_A & eleves_B
difference_symetrique = eleves_A ^ eleves_B

print("Dans le groupe A seulement :", groupe_A_seulement)
print("Présents dans les deux groupes :", eleves_communs)
print("Différence symétrique (dans un seul groupe) :", difference_symetrique)
