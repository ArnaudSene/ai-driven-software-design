# Matrice de traçabilité — Réservation de courts

<!-- Les liens vivent dans les éléments : une règle cite ses cas d'utilisation, un critère ce qu'il
     vérifie, un scénario ses origines (principes § 12). La section 1 en est calculée par le validateur
     du guide, `python3 scripts/check_design.py --project <PROJECT_DIR> --write-matrix`, au temps
     « Consigner » de chaque phase ; le validateur échoue tant qu'elle est en retard. Ne jamais la
     modifier à la main. Les sections 2 à 4 s'écrivent à la main.
     Les tests se tracent dans le code : chaque test cite l'identifiant qu'il vérifie
     (principes § 8.2). -->

## 1. Matrice générée

<!-- spec-contract:matrix:begin 1.0 -->

*Généré par `scripts/check_design.py --write-matrix` à partir des liens écrits dans les éléments. Ne pas modifier à la main.*

### Cas d'utilisation

| Cas d'utilisation (UC) | Statut | Priorité | Objectifs (BO) | Règles (BR) | Critères (AC) | Interaction (IR) |
|---|---|---|---|---|---|---|
| UC-1 | Validé | Must | BO-1, BO-2 | BR-1, BR-2 | AC-1 | IR-1 |
| UC-2 | Validé | Should | BO-1 | — | AC-2 | — |
| UC-3 | Validé | Won't | BO-2 | BR-3 | — | — |

### Règles métier et exigences d'interaction

| Élément | Statut | Priorité | Cas d'utilisation (UC) | Exemples | Critères (AC) |
|---|---|---|---|---|---|
| BR-1 | Validé | Must | UC-1 | BR-1.E1, BR-1.E2, BR-1.E3 | AC-1 |
| BR-2 | Validé | Should | UC-1 | BR-2.E1 | — |
| BR-3 | Abandonné | Won't | UC-3 | — | — |
| IR-1 | Validé | Should | UC-1 | IR-1.E1, IR-1.E2 | — |

### Scénarios qualité

| Scénario (QS) | Statut | Priorité | Origine | Décisions (ADR) |
|---|---|---|---|---|
| QS-1 | Validé | Must | BO-2, C-1 | ADR-0001 |
| QS-2 | Validé | Should | BO-2, IR-1 | — |

### Orphelins

| Élément | Lien manquant |
|---|---|

<!-- spec-contract:matrix:end -->

## 2. Menaces

| Menace (T) | Mesure | ADR / BR / QS | Vérification | Statut |
|---|---|---|---|---|
| T-n (exemple) | | | | Ouverte |

## 3. Correspondance des sources

<!-- Pour une conception transposée d'un existant (principes § 16.2.5) : chaque passage
     transposé et les identifiants qu'il a reçus, ou la correspondance ancien → nouvel identifiant. -->

| Source et passage | Identifiants attribués | Phase | Remarque |
|---|---|---|---|
| | | | |

## 4. Décisions sur les orphelins

<!-- Ce que le décideur a décidé pour chaque orphelin que liste la section 1. -->

| Date | Élément | Lien manquant | Action |
|---|---|---|---|
| | | | |
