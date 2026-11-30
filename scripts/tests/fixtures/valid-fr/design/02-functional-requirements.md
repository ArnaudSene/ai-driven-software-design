# 02 — Exigences fonctionnelles — Réservation de courts

| Statut | Version | Date | Gate |
|---|---|---|---|
| Validé | 1.0 | 2026-01-15 | G2 : 2026-01-15 |

## 1. Conventions

Cadre Volere pour les exigences, Example Mapping pour les exemples.

## 2. Acteurs

| Acteur | Partie prenante | Description |
|---|---|---|
| Membre | SH-1 | Réserve et annule des courts |

## 3. Inventaire des cas d'utilisation

| Id | Titre |
|---|---|
| UC-1 | Réserver un court |
| UC-2 | Annuler une réservation |
| UC-3 | Réserver un cours |

## 4. Cas d'utilisation

### UC-1 — Réserver un court

- **Statut** : Validé
- **Acteur principal** : Membre (SH-1)
- **Objectif** : Tenir un court libre à l'heure choisie.
- **Objectifs métier** : BO-1, BO-2
- **Préconditions** : Le membre est connecté.
- **Garanties en cas de succès** : Le court est tenu pour le membre.
- **Garanties minimales** : Aucun court n'est tenu deux fois.
- **Priorité** : Must — une double réservation reste silencieuse jusqu'à ce que les membres se croisent sur le court.
- **Scénario nominal** :
  1. Le membre choisit un créneau libre.
  2. Le système tient le court et confirme.
- **Extensions** :
  - 2a. Si le créneau a été pris entre-temps, alors le système le dit et montre les créneaux libres.

### UC-2 — Annuler une réservation

- **Statut** : Validé
- **Acteur principal** : Membre (SH-1)
- **Objectif** : Libérer un court réservé par erreur.
- **Objectifs métier** : BO-1
- **Préconditions** : Le membre tient une réservation.
- **Garanties en cas de succès** : Le court est de nouveau libre.
- **Garanties minimales** : La réservation est soit gardée, soit annulée, jamais à moitié.
- **Priorité** : Should
- **Scénario nominal** :
  1. Le membre annule la réservation.
  2. Le système libère le court.
- **Extensions** :
  - 1a. Si le créneau a commencé, alors le système refuse.

### UC-3 — Réserver un cours

- **Statut** : Validé
- **Acteur principal** : Membre (SH-1)
- **Objectif** : Réserver un cours avec un entraîneur.
- **Objectifs métier** : BO-2
- **Préconditions** : —
- **Garanties en cas de succès** : —
- **Garanties minimales** : —
- **Priorité** : Won't — les cours restent à l'accueil dans cette version.
- **Scénario nominal** : —
- **Extensions** : —

## 5. Règles métier

### BR-1 — Un court par créneau

- **Statut** : Validée
- **Règle** : Quand un membre réserve un créneau, le système doit le refuser si le court est déjà tenu pour ce créneau.
- **Critère de conformité** : deux réservations du même court pour le même créneau ne réussissent jamais toutes les deux.
- **Exemples** :
  - BR-1.E1 (nominal) — Étant donné le court C1 libre à 18:00, quand Alice le réserve, alors la réservation réussit.
  - BR-1.E2 (limite) — Étant donné Alice et Bob qui réservent le court C1 à 18:00 à la même seconde, quand les deux demandes arrivent, alors l'une réussit et l'autre est refusée.
  - BR-1.E3 (échec) — Étant donné le court C1 tenu par Bob à 18:00, quand Alice le réserve, alors la réservation est refusée.
- **Source** : SRC-1 § 3
- **Justification** : deux membres sur un court est la plainte que l'accueil entend le plus.
- **Priorité** : Must — une double réservation reste silencieuse jusqu'à ce que les membres se croisent sur le court.
- **Cas d'utilisation** : UC-1

### BR-2 — Limite hebdomadaire

- **Statut** : Validée
- **Règle** : Le système doit refuser une réservation au-delà de trois par membre et par semaine.
- **Critère de conformité** : une quatrième réservation dans la même semaine est refusée.
- **Exemples** :
  - BR-2.E1 (nominal) — Étant donné Alice avec deux réservations cette semaine, quand elle en fait une troisième, alors elle réussit.
- **Source** : décideur, 2026-01-14 (OD-3)
- **Justification** : les courts sont rares aux heures de pointe.
- **Priorité** : Should
- **Cas d'utilisation** : UC-1

### BR-3 — Prix d'un cours

- **Statut** : Abandonnée (2026-01-08, avec UC-3)
- **Règle** : —
- **Critère de conformité** : —
- **Exemples** :
- **Source** : SH-2
- **Justification** : —
- **Priorité** : Won't
- **Cas d'utilisation** : UC-3

## 6. Exigences d'interaction

### IR-1 — Voir les créneaux libres

- **Statut** : Validée
- **Exigence** : Quand le membre ouvre la réservation, l'utilisateur doit pouvoir voir les créneaux libres du jour.
- **Critère de conformité** : chaque créneau libre du jour est affiché.
- **Exemples** :
  - IR-1.E1 (nominal) — Étant donné trois créneaux libres, quand le membre ouvre la réservation, alors les trois créneaux sont affichés.
  - IR-1.E2 (limite) — Étant donné aucun créneau libre, quand le membre ouvre la réservation, alors il en est informé.
- **Source** : SH-1
- **Justification** : un membre choisit un créneau à vue.
- **Priorité** : Should
- **Cas d'utilisation** : UC-1

## 7. Critères d'acceptation

### AC-1 — Un membre réserve un court libre

- **Statut** : Validé
- **Vérifie** : UC-1, BR-1

```gherkin
@AC-1
Scenario: A member books a free court
  # The confirmation text is the one the desk prints today.
  Given a member "alice" with no booking this week
    And the court "C1" is free on 2026-03-10 at 18:00
  When "alice" books the court "C1" on 2026-03-10 at 18:00
  Then the booking is confirmed
    And the confirmation reads:
      """
      Court C1, 2026-03-10, 18:00
      """
```

### AC-2 — Un membre annule une réservation

- **Statut** : Validé
- **Vérifie** : UC-2

```gherkin
@AC-2
Scenario: A member cancels a booking
  Given the bookings:
    | member | court | slot             |
    | alice  | C1    | 2026-03-10 18:00 |
  When "alice" cancels her booking of the court "C1"
  Then the court "C1" is free on 2026-03-10 at 18:00
```
