# Annulation

## Cas d'utilisation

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

## Critère d'acceptation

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
