# Pierre / Feuille / Ciseaux — OpenCV

Jeu local avec webcam et interface OpenCV. Python 3.9 ou plus récent.

## Lancer

Depuis la racine du projet, avec l'environnement existant :

```sh
.venv/bin/python src/main.py
```

Sur Windows : `.venv\Scripts\python.exe src/main.py`.
Pour installer dans un nouvel environnement : `python -m pip install -r requirements.txt`.
Une autre caméra peut être sélectionnée avec `--camera 1`.
`python -m src.main` fonctionne aussi. Importer les modules ne lance pas la webcam.

## Première utilisation

1. Fixer la caméra, choisir un fond immobile et éviter le contre-jour.
2. Retirer la main du cadre puis appuyer sur **B**. Garder le cadre vide pendant la capture d'environ une seconde.
3. Placer la main entière dans le cadre, doigts orientés vers le haut et avant-bras entrant par le bas.
4. Pour adapter la reconnaissance à votre main, montrer **pierre** puis appuyer sur **1**. Garder la pose jusqu'à la fin du compteur de 20 échantillons. Répéter avec **2** pour feuille et **3** pour ciseaux. Le système laisse une seconde après la touche pour prendre la pose.
5. Une fois les trois gestes mémorisés, les profils personnalisés remplacent les règles générales. Appuyer sur **Espace** pour une manche de trois secondes ; garder le geste stable à la fin.

L'apprentissage est propre à la session. **B** efface les profils, annule la manche et recapture le fond, sans effacer les scores. Refaire les trois gestes après un déplacement de caméra ou un changement important de lumière. **R** remet les scores à zéro et annule la manche, mais conserve le fond et les profils.

| Touche | Action |
| --- | --- |
| B | Capture du fond sur plusieurs images |
| 1 / 2 / 3 | Apprendre pierre / feuille / ciseaux |
| Espace | Lancer une manche |
| D | Afficher/masquer les diagnostics |
| R | Réinitialiser le jeu |
| Q ou Échap | Quitter |

Cliquer dans une fenêtre OpenCV pour lui donner le focus clavier.

## Détection et limites

- Soustraction du fond avec compensation d'une variation uniforme d'exposition et seuil tenant compte du bruit observé.
- Nettoyage morphologique, rejet des contours trop petits, multiples ou coupés sur les bords supérieur et latéraux.
- Estimation de la paume par transformée de distance ; retrait de la partie inférieure de l'avant-bras avant de compter les creux entre doigts.
- Profils personnalisés : médiane de 20 observations pour chacun des trois gestes, avec rejet des exemples trop éloignés ou ambigus.
- Stabilisation pendant 0,35 seconde. La barre représente la durée de stabilité, **pas une probabilité que le geste soit correct**.
- Un geste absent, ambigu ou encore instable à la fin d'une manche ne donne aucun point.

Cette méthode classique OpenCV n'est pas un modèle de suivi des articulations. Elle suppose une main verticale, un fond stable et une silhouette bien séparée du fond. Elle n'assure pas la reconnaissance dans toutes les orientations, avec des objets en mouvement derrière la main ou une segmentation dégradée. L'apprentissage ne répare pas un mauvais masque.

En mode **D**, `Hand Mask` montre la silhouette analysée et `Hand Contour` montre le contour vert, l'enveloppe bleue, la paume et la ligne orange de coupe de l'avant-bras. Si le masque inclut le décor ou coupe la main, recapturer le fond et ajuster l'éclairage.

## Organisation et vérifications

- `src/vision.py` : capture du fond, segmentation et extraction des caractéristiques.
- `src/gestures.py` : règles, profils personnalisés et stabilisation.
- `src/game.py` : règles et état d'une manche.
- `src/interface.py` : dessin de l'interface.
- `src/main.py` : caméra, clavier et coordination.

```sh
.venv/bin/python -B -m unittest discover -s tests -v
```

Les tests couvrent les règles, les changements d'état, la caméra simulée et des silhouettes synthétiques à plusieurs tailles. Ils ne mesurent pas la précision sur de vraies mains. Pour valider à la webcam, essayer chaque geste sur plusieurs manches, en variant légèrement la distance, et noter les erreurs entre pierre, feuille, ciseaux et geste invalide.
