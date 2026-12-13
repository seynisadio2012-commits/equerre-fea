# Étude paramétrique d'une équerre en aluminium : minimiser le volume sous une contrainte limite

FreeCAD FEM (CalculiX, Gmsh) · Python · simulation de contrôle ANSYS

## Résumé

27 géométries d'une équerre en aluminium (épaisseur, longueur de branche, largeur) sont calculées automatiquement par éléments finis. L'objectif est de trouver la plus légère dont la contrainte de von Mises maximale reste sous 180 MPa.

- **16 géométries sur 27** respectent la limite (pour une équerre boulonnée par le trou de la branche verticale).
- La plus légère : **t = 8 mm, L = 60 mm, w = 40 mm → 34,0 cm³ pour 103 MPa**.
- Contrôle ANSYS à conditions identiques : **même déplacement maximal** (0,257 contre 0,258 mm) ; contrainte maximale 29 % plus faible (73 contre 103 MPa).
- L'épaisseur est le paramètre le plus efficace ; la longueur de branche aggrave fortement la contrainte ; la largeur apporte peu.

Rapport détaillé : [`docs/rapport_equerre_parametrique.pdf`](docs/rapport_equerre_parametrique.pdf)

## Origine de l'étude

Étude inspirée d'un tutoriel vidéo d'étude paramétrique d'équerre sous FreeCAD : <https://www.youtube.com/watch?v=J5qM8EjD3uQ> (openCAE solutions).
Le code a été adapté et modifié. Ajouts de l'auteur : raffinement du maillage proportionnel à l'épaisseur, gestion des calculs échoués (`try/except`), post-traitement et figures, simulation de contrôle sous ANSYS.

## Cas d'étude

| Élément | Choix |
|---|---|
| Géométrie | Équerre en L, congé au pli, un trou de Ø 12 mm par branche (plan ci-dessous) |
| Paramètres | t ∈ {5, 8, 10} mm ; L ∈ {60, 90, 120} mm ; w ∈ {40, 50, 60} mm (27 combinaisons) |
| Matériau (FreeCAD) | Aluminium générique : E = 70 GPa, ν = 0,35, ρ = 2 700 kg/m³ |
| Fixation | Paroi cylindrique du trou de la branche verticale (rigide, type boulon) |
| Chargement | 500 N au niveau du trou de la branche horizontale, verticalement vers le bas |
| Maillage | Gmsh, tétraèdres du second ordre ; taille max = t/2, raffinement local = t/10 |
| Solveur | CalculiX (statique linéaire) via FreeCAD 1.1 |
| Critère | σ von Mises max < 180 MPa (≈ 64 % de la limite d'élasticité de 280 MPa de la fiche de l'alliage standard d'ANSYS) |

![Plan de l'équerre](docs/plan_equerre.png)

## Résultats

![Front de Pareto](results/post_processing/stress_vs_volumes_with_pareto.png)

Front de Pareto :

| t (mm) | L (mm) | w (mm) | Contrainte max (MPa) | Volume (cm³) |
|---|---|---|---|---|
| 8 | 60 | 40 | 103,4 | 34,0 |
| 10 | 60 | 40 | 64,4 | 41,7 |
| 10 | 60 | 50 | 60,0 | 52,7 |
| 10 | 60 | 60 | 57,4 | 63,7 |

Passer de 34,0 à 41,7 cm³ (+23 % de volume) réduit la contrainte de 38 % ; au-delà, les gains sont faibles (≈ 7 % puis 4 %).

Influence des paramètres :

![Épaisseur](results/post_processing/Variation_thickness.png)
![Largeur](results/post_processing/Variation_width.png)
![Longueur](results/post_processing/Variation_leg_length.png)

## Simulation de contrôle ANSYS (pièce 8/60/40, 500 N, mêmes conditions que FreeCAD)

Paroi du trou de la branche verticale bloquée, force de 500 N vers le bas sur le trou de la branche horizontale, aluminium E = 70 GPa, ν = 0,35, ρ = 2 700 kg/m³, taille d'éléments 1 mm.

| Déformée totale (max 0,257 mm) | Contrainte de von Mises (max 72,9 MPa) |
|---|---|
| ![Déformée](ansys/ansys_deformee_totale.png) | ![von Mises](ansys/ansys_contrainte_von_mises.png) |

| Cas à 500 N | ANSYS | FreeCAD |
|---|---|---|
| Déplacement maximal | 0,257 mm | 0,258 mm |
| Contrainte de von Mises maximale | 72,9 MPa | ≈ 103 MPa |
| Taille d'éléments | 1 mm | 4 mm (raffinement local 0,8 mm) |

- **La rigidité concorde** (écart de 0,2 %) : la modélisation est validée.
- **La contrainte maximale diffère de 29 %**. Elle est située, dans les deux cas, au bord du trou bloqué rigidement (singularité numérique sensible au maillage). Les tailles locales d'éléments sont voisines (1 mm sous ANSYS ; 4 mm avec raffinement local de 0,8 mm sous FreeCAD) : la taille seule n'explique donc pas l'écart. À confirmer par une étude de convergence dans chaque logiciel.
- **Sensibilité à la fixation :** avec la face arrière entière bloquée (autre simulation ANSYS, réalisée avec l'alliage standard d'origine, E = 71 GPa), le déplacement maximal tombe à 0,085 mm (pièce environ 3 fois plus rigide) et la contrainte équivalente estimée à ≈ 53 MPa.

## Limites

- Analyse statique linéaire, fixation idéale, charge simplifiée ; les maxima de contrainte sont des valeurs locales.
- **Pas d'étude de convergence du maillage.**
- Grille de 3 niveaux par paramètre ; pas de validation expérimentale.
- **Sensibilité à la fixation et au maillage** : la paroi du trou bloquée rigidement crée une concentration locale ; la rigidité est validée par ANSYS, mais la contrainte maximale diffère de 29 % entre les deux logiciels et dépend du maillage.

## Perspectives

Étudier la convergence de la contrainte maximale dans chaque logiciel pour expliquer l'écart FreeCAD / ANSYS ; ajout de la flèche comme second critère.

## Contenu du dépôt

```
equerre-fea/
├── README.md
├── .gitignore
├── cad/
│   └── L_bracket.FCStd
├── scripts/
│   ├── parametric_calculation.FCMacro
│   ├── post_processing_results.py
│   └── verification/              (facultatif : check_8_60_40.FCMacro, inspect_constraints.FCMacro)
├── results/
│   ├── export_full.txt            (+ export_thickness.txt, export_leg.txt, ...)
│   ├── post_processing/           (figures PNG + pareto_export.txt)
│   ├── stress_images/             (captures FreeCAD Stress_*.png)
│   └── verification_8_60_40/      (inspection_contraintes.txt, résumé nettoyé)
├── ansys/                         (captures ANSYS : conditions, déformée, von Mises, GIF)
└── docs/
    ├── rapport_equerre_parametrique.pdf
    └── plan_equerre.png
```

## Reproduire

1. Ouvrir `cad/L_bracket.FCStd` dans FreeCAD (atelier FEM) et lancer `scripts/parametric_calculation.FCMacro`.
2. Lancer `python scripts/post_processing_results.py` (NumPy, Matplotlib).

## Contact

Mohamed Seyni SADIO · [LinkedIn](https://www.linkedin.com/in/s-seyni-972957308) · [GitHub](https://github.com/seynisadio2012-commits)
