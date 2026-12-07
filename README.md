# À quel prix optimal vendre les derniers sièges d'un avion ?

**Yield management aérien : la règle de Littlewood, démontrée puis vérifiée par simulation.**
Recherche opérationnelle · probabilités (loi de Poisson) · simulation Monte-Carlo · Python, NumPy, Manim

![Revenu moyen selon le nombre de places protégées](figures/revenu_seuil.png)

📄 [Rapport PDF (7 pages)](dernier_siege_rapport.pdf) · 🎬 Vidéo explicative : [français](dernier_siege_video_fr.mp4) · [anglais](dernier_siege_video_en.mp4) · 🇬🇧 [Version anglaise de ce projet](https://github.com/Ashraf-Parasha/last-seat-airline-pricing)

## Problématique

Un A320 de 180 places vend deux tarifs : 80 € pour les clients qui réservent tôt, 250 € pour ceux qui
arrivent tard. Si la compagnie vend tout au tarif bas, elle remplit l'avion mais refuse ensuite des
clients prêts à payer 250 €. **À partir de quel prix faut-il accepter de vendre un siège, et combien de
places faut-il garder pour le plein tarif ?**

## Réponse en une ligne

Un siège vaut son coût d'opportunité, le **prix seuil** `π(x) = 250 × P(D_plein ≥ x)` quand il reste `x`
places. Le tarif bas n'est rentable que tant qu'il reste plus de **48 places** : protéger ces 48 sièges
augmente le revenu moyen du vol de **47,9 %**.

## Données et hypothèses

Projet de modélisation, sans jeu de données externe. Les paramètres sont réalistes pour un court-courrier :

- demande plein tarif ~ Poisson(45), demande tarif bas ~ Poisson(200) ;
- les clients tarif bas réservent tous avant les clients plein tarif ;
- ni annulation, ni surréservation (surbooking), ni concurrence.

## Méthode

1. **Règle de Littlewood (1972).** On protège une place de plus tant que `250 × P(D_plein ≥ y) > 80`.
   Avec Poisson(45) : `P(D ≥ 48) = 0,347 > 0,32` et `P(D ≥ 49) = 0,295 < 0,32`, donc **y\* = 48**.
2. **Grille de prix seuils.** Valeur du x-ième siège restant, de 0 € (avion vide) à environ 250 € (dernier siège).
3. **Vérification par simulation.** 1 000 vols simulés (puis 100 000), balayage des 181 seuils possibles,
   comparaison avec la politique « premier arrivé, premier servi ».

## Résultats

| Indicateur | Valeur |
|---|---|
| Seuil de Littlewood (théorie) | **48 places sur 180** |
| Meilleur seuil simulé (1 000 vols / 100 000 vols) | 48 / 48 |
| Revenu moyen, premier arrivé premier servi | 14 472 € |
| Revenu moyen, 48 places protégées | 21 411 € |
| Gain | **+47,9 %** (+11,1 % si la demande tarif bas tombe à 150) |

Le maximum simulé retombe exactement sur le seuil théorique : la règle analytique suffit, sans optimisation numérique.

## Limites

- Deux classes tarifaires et des demandes indépendantes ; en pratique, les clients basculent d'un tarif à l'autre.
- Ordre d'arrivée strict (tarif bas d'abord) ; les modèles dynamiques (programmation dynamique) lèvent cette hypothèse.
- Pas d'annulations ni de surréservation, qui pèsent beaucoup dans le revenu réel d'un vol.

## Reproduire

```bash
pip install -r requirements.txt
python dernier_siege.py          # calcul de Littlewood, simulation, figure, results.json
```

Vidéo (facultatif, Manim) :

```bash
python musique.py 330            # nappe sonore synthétisée -> musique_nappe.wav (non versionnée, 55 Mo)
LANGUE=fr manim -qh --frame_rate 30 -o dernier_siege_video_fr scene_siege.py Explication
LANGUE=en manim -qh --frame_rate 30 -o dernier_siege_video_en scene_siege.py Explication
```

Rapport : `cd rapport && python donnees.py && pdflatex rapport.tex` (figures pgfplots, style commun `rapport-ash.sty`).

## Structure du dépôt

| Fichier | Rôle |
|---|---|
| `dernier_siege.py` | Littlewood, simulation, balayage des seuils, figure (environ 50 lignes, NumPy) |
| `scene_siege.py` | Vidéo explicative Manim, bilingue (`LANGUE=fr` ou `en`) |
| `musique.py` | Nappe sonore de la vidéo, synthétisée en NumPy (libre de droits) |
| `dernier_siege_video_fr.mp4`, `_en.mp4` | Vidéos de 5 min 32, sous-titrées, sans voix off |
| `dernier_siege_rapport.pdf`, `rapport/` | Rapport de 7 pages et sa source LaTeX |

## Référence

K. Littlewood (1972), *Forecasting and control of passenger bookings*, AGIFORS Symposium.

---

Bilal Ashraf · Master en Ingénierie Mathématique, Université Côte d'Azur
