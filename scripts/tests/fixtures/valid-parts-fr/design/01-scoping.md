# 01 — Cadrage — Réservation de courts

| Statut | Version | Date | Gate |
|---|---|---|---|
| Validé | 1.0 | 2026-01-10 | G1 : 2026-01-10 |

## 1. Vision

> **Pour** les membres d'un club de tennis **qui** réservent un court par téléphone, **Réservation de courts** est un service web **qui** montre les courts libres et les réserve aussitôt. **Contrairement** à la ligne téléphonique, il répond à toute heure.

**Problème actuel** : l'accueil ne prend les réservations par téléphone qu'aux heures d'ouverture.

## 2. Parties prenantes (`SH-n`)

| Id | Partie prenante | Couche (produit, système, organisation, environnement) | Intérêt | Influence | Représentant | Statut |
|---|---|---|---|---|---|---|
| SH-1 | Membres du club | produit | Réserver un court à toute heure | Moyenne | le délégué des membres | Validée |
| SH-2 | Accueil du club | organisation | Moins d'appels | Haute | la responsable de l'accueil | Validée |

### Contexte d'usage (esquisse)

| Groupe d'utilisateurs (SH) | Caractéristiques | Objectifs | Tâches principales | Environnement d'usage |
|---|---|---|---|---|
| SH-1 | Adultes, usage occasionnel | Jouer à l'heure choisie | Trouver un court, le réserver, annuler | Téléphone, en extérieur |

## 3. Objectifs métier (`BO-n`)

| Id | Objectif | Indicateur | Valeur de départ | Cible | Échéance | Source | Statut |
|---|---|---|---|---|---|---|---|
| BO-1 | Passer les réservations en ligne | Part des réservations faites en ligne | 0 % | [seuil à fixer] (OD-1) | Fin 2026 | SH-2, entretien du 2026-01-04 | Validé |
| BO-2 | Libérer l'accueil aux heures de pointe | Appels par jour à l'accueil | 40 (SRC-1 § 2) | 10 | Fin 2026 | SH-2 | Validé |
| BO-3 | Vendre les cours en ligne | — | — | — | — | SH-2 | Abandonné (2026-01-08 : hors de la première version) |

## 4. Périmètre

**Dans le périmètre**
- Réserver et annuler un court.

**Hors périmètre** (au moins trois éléments)
- Payer en ligne.
- Réserver un cours.
- Gérer les tournois.

**Plus tard**
- Une liste d'attente.

## 5. Contraintes (`C-n`)

| Id | Contrainte | Type (budget, délai, légal, technique, organisation) | Source | Négociable ? | Statut |
|---|---|---|---|---|---|
| C-1 | Un créneau dure une heure | organisation | SRC-1 § 3 | Non | Validée |

## 6. Existant

| Élément existant | Nature (système, données, processus manuel, tableur) | Relation au projet (remplacé, intégré, conservé) | Données à reprendre ? |
|---|---|---|---|
| Cahier de réservation papier | processus manuel | remplacé | Non |

## 7. Hypothèses et risques initiaux

Consignés dans les registres de `STATE.md` : H-1, R-1.

## 8. Profil du projet

**Profil retenu** : Produit

**Justification** : de vrais membres, plusieurs années de vie.
