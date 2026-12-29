# Une batterie plus grande serait-elle utile ?

Pour un foyer à Antananarivo le 1er octobre 2025, choisissez la météo habituelle (`typical`), 4 kWc de panneaux, 8 kWh de consommation et une batterie de 1 kWh. Gardez les autres valeurs par défaut. Ouvrez **Comparer les capacités de stockage → Essayer cette capacité** et relancez la simulation. Avec 3,6 kWh de stockage, le déficit passe de **3,074 à 1,040 kWh**. Le soleil de midi ne peut pas couvrir le déficit du matin.

La [recherche de capacité](../src/inference/battery.py) conserve la demande et la production horaires, les limites de charge et de décharge, le rendement et le pourcentage de réserve. À pourcentage de charge initiale constant, une plus grande batterie apporterait de l’énergie supplémentaire dès le départ. HELIO conserve donc l’écart initial à la réserve en kWh. Une batterie de 1 kWh chargée à 55 % avec une réserve de 15 % dispose de 0,4 kWh au-dessus de cette réserve. Pour 3,6 kWh, le niveau initial devient 15 % + 100 × 0,4 / 3,6 ≈ 26,11 %.

Dans ces conditions, augmenter la capacité ne peut pas accroître le déficit. Une recherche dichotomique détermine la plus petite capacité supérieure, par pas de 0,1 kWh, qui atteint à 10⁻⁸ kWh près le déficit minimal obtenu au plafond de 1 000 kWh fixé par l’API. HELIO affiche la comparaison à partir d’un gain d’environ 1 Wh. Le champ `recommendations[].storage` renvoie le niveau de charge initial, la capacité et les déficits évité et restant. Utilisez les valeurs non arrondies pour reproduire le calcul. La météo en direct peut changer entre deux requêtes.

## Expérience du 1er octobre 2025

Chaque ligne cumule 20 simulations couvrant cinq villes et quatre [profils](../configs/project.json). Chaque simulation commence sans batterie ou avec la capacité prévue pour le profil. La dernière colonne utilise la capacité proposée lorsqu’elle apporte un gain. Les horaires de consommation restent identiques.

| Météo | Stockage initial | Cas améliorés | Déficit avant (kWh) | Déficit après (kWh) |
| --- | --- | ---: | ---: | ---: |
| Nuageux | Aucun | 18/20 | 164,078 | 119,220 |
| Habituelle | Aucun | 20/20 | 117,679 | 46,469 |
| Ciel dégagé | Aucun | 20/20 | 112,402 | 44,360 |
| Nuageux | Profil par défaut | 0/20 | 14,230 | 14,230 |
| Habituelle | Profil par défaut | 0/20 | 0 | 0 |
| Ciel dégagé | Profil par défaut | 0/20 | 0 | 0 |

Exécutez `python -m scripts.compare_storage` pour [reproduire la comparaison](../scripts/compare_storage.py), vérifier chaque proposition et chronométrer la recherche. Les [tests](../tests/unit/test_storage.py) comparent la dichotomie à une recherche exhaustive sur des cas contrôlés. Cette journée simulée ne permet pas de conclure sur la fiabilité annuelle, le coût optimal ou la précision sur le terrain.
