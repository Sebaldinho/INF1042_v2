# Projet Pygame — versions 1, 2 et 3

Utilisez Python 3.13 ou une version antérieure, puis installez Pygame dans cet interpréteur :

```powershell
py -3.13 -m pip install pygame
```

Lancez `main.py` depuis le dossier de la version choisie :

```powershell
cd exercices/module_05/tache_03/v1
py -3.13 main.py
```

Remplacez `v1` par `v2` ou `v3` pour jouer aux autres versions. Les commandes `cd` et de lancement doivent être exécutées depuis la racine du dépôt.

## Version 3 — autres éléments de jeu (tâche 04)

La version 3 intègre les systèmes de la tâche 04 :

1. **Gravité & saut** : `velocity_y += GRAVITY * dt`, remise à zéro au sol et sur les plateformes (`player.py`).
2. **Projectiles** : classe `Projectile` (hérite de `pygame.sprite.Sprite`) qui appelle `.kill()` hors de l'écran (`projectile.py`).
3. **Ennemis & patrouille** : déplacement automatique entre deux bornes et collision avec le joueur (`enemy.py`).
4. **Vies & invincibilité** : 3 vies, clignotement et minuterie d'invincibilité après un impact (`player.py`).
5. **Collectibles & score** : `pygame.sprite.spritecollide()` pour ramasser les pièces (+10) et toucher les ennemis (+25) (`main.py`).

Contrôles : ←/→ ou A/D pour bouger, ↑/W pour sauter, Espace pour tirer, R pour recommencer après la fin de la partie.
