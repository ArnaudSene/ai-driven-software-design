# État de la conception — Réservation de courts

## 1. Situation

| Clé | Valeur |
|---|---|
| Projet | Réservation de courts |
| Répertoire de conception | `design/` |
| Profil | Produit (décideur, 2026-01-05) |
| Mode d'interaction | Atelier |
| Phase en cours | 4 — Modélisation du domaine |
| Temps de boucle | 1 — Charger |
| Prochaine action | Charger la phase 4 |
| Dernière mise à jour | 2026-01-20 |

## 2. Registre des sources (`SRC-n`)

| Id | Titre | Emplacement | Version lue (numéro, date ou commit) | Phases alimentées | Statut (à transposer, transposée, archivée) |
|---|---|---|---|---|---|
| SRC-1 | Règlement du club, édition 2026 | `reglement-club.md` | 2026-01-02 | 1, 2 | Transposée |

## 3. Gates

| Gate | Date | Décision | Dérogations | OD (décisions ouvertes) rattachées, non tranchées |
|---|---|---|---|---|
| G1 | 2026-01-10 | Validée (« je valide G1 ») | Aucune | OD-1 |
| G2 | 2026-01-15 | Validée | Aucune | OD-1 |
| G3 | 2026-01-20 | Validée | QS-2 : sa mesure attend le premier incrément | OD-1, OD-2 |
| G4 | | | | |

## 4. Questions en attente

1. Aucune.

## 5. Registre des décisions ouvertes (`OD-n`)

| Id | Question | Options | Recommandation | Bloque | Responsable | Échéance | Statut | Résolution |
|---|---|---|---|---|---|---|---|---|
| OD-1 | Part visée des courts réservés en ligne | a) [seuil à fixer] | Mesurer d'abord | BO-1 | décideur | Phase 3 | Ouverte | |
| OD-2 | Délai maximal de confirmation | a) à mesurer sur le réseau du club | a | QS-1 | décideur | Phase 6 | Ouverte | |
| OD-3 | Faut-il une limite de réservations par semaine ? | a) oui ; b) non | a | BR-2 | décideur | Phase 2 | Tranchée | → BR-2 (décideur, 2026-01-14) |

## 6. Registre des hypothèses (`H-n`)

| Id | Hypothèse | Source | Vérification prévue (comment, quand) | Statut |
|---|---|---|---|---|
| H-1 | Les membres réservent depuis un téléphone | SH-1, entretien du 2026-01-04 | Enquête avant la phase 5 | À vérifier |

## 7. Registre des risques (`R-n`)

| Id | Risque | Type (projet, technique, dette) | Probabilité | Impact | Réponse (éviter, réduire, transférer, accepter) | Action | Incrément | Statut |
|---|---|---|---|---|---|---|---|---|
| R-1 | Le réseau du club est lent aux heures de pointe | technique | Moyenne | Moyen | réduire | mesurer en phase 6 | | Ouvert |

## 8. Journal

| Date | Phase | Événement |
|---|---|---|
| 2026-01-04 | 1 | Initialisation de la conception. |
| 2026-01-10 | 1 | G1 validée. |
| 2026-01-15 | 2 | G2 validée. |
| 2026-01-20 | 3 | G3 validée, avec une dérogation sur QS-2. |
