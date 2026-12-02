# 02 — Exigences fonctionnelles — <Nom du projet>

| Statut | Version | Date | Gate |
|---|---|---|---|
| Brouillon | 0.1 | <AAAA-MM-JJ> | G2 : — |

## 1. Conventions

Cadre Volere pour les exigences, Example Mapping pour les exemples. Chaque règle porte : **Règle**, **Critère de conformité**, **Exemples**, **Source**, **Justification**, **Priorité**.

Un critère de conformité doit produire un test qui échoue de façon déterministe. Ceux qui attendent une valeur du décideur sont marqués **[seuil à fixer]** et rattachés à une OD (décision ouverte).

Priorité : *Must* si le relâchement produit une erreur irrattrapable ou silencieuse ; *Should* s'il produit une erreur coûteuse mais visible ; *Could* pour le confort ; *Won't* pour l'exclu de cette version.

<!-- Un outil lit ce fichier (contrat de spec, docs/spec-contract.md du guide). Chaque élément est un
     titre « ### X-n — Titre » suivi de ses champs « - **Libellé** : valeur » ; garder les libellés.
     Chaque élément a un Statut : Proposé, Validé, Abandonné ou Remplacé par X-n.
     Un lien s'écrit dans l'élément qui dépend de l'autre : une règle cite ses cas d'utilisation,
     un critère cite ce qu'il vérifie ; les liens inverses sont calculés dans traceability.md. -->

<!-- Un livrable long peut se découper en parties (contrat de spec § 3.1) : placer des blocs dans
     des fichiers `02-functional-requirements/<partie>.md`, lus dans l'ordre alphabétique, et lister
     chaque partie dans ce fichier avec un lien. Ce fichier garde son en-tête et l'inventaire des
     cas d'utilisation ; une partie contient des blocs et n'a pas d'en-tête. -->

## 2. Acteurs

| Acteur | Partie prenante | Description |
|---|---|---|
| | SH-n | |

## 3. Inventaire des cas d'utilisation

<!-- Identifiant et titre de chaque cas d'utilisation, dans l'ordre de la section 4. L'outil vérifie que
     cette liste correspond aux cas d'utilisation définis plus bas. -->

| Id | Titre |
|---|---|
| UC-1 | <Titre> |

## 4. Cas d'utilisation

### UC-1 — <Titre>

- **Statut** : Proposé
- **Acteur principal** :
- **Objectif** :
- **Objectifs métier** : BO-n
- **Préconditions** :
- **Garanties en cas de succès** :
- **Garanties minimales** :
- **Priorité** :
- **Scénario nominal** :
  1. L'acteur …
  2. Le système …
- **Extensions** :
  - 2a. Si …, alors le système …

## 5. Règles métier

### BR-1 — <Titre court>

- **Statut** : Proposé
- **Règle** : <énoncé unique, de préférence au format EARS (Easy Approach to Requirements Syntax)>
- **Critère de conformité** : <condition mesurable>
- **Exemples** :
  - BR-1.E1 (nominal) — Étant donné …, quand …, alors …
  - BR-1.E2 (limite) — Étant donné …, quand …, alors …
- **Source** : <SH-n, document, loi, décideur à une date>
- **Justification** : <pourquoi la règle existe>
- **Priorité** : <Must / Should / Could / Won't — conséquence du relâchement>
- **Cas d'utilisation** : UC-n

## 6. Exigences d'interaction

<!-- Pour chaque cas d'utilisation dont l'acteur est humain : ce que l'utilisateur doit
     pouvoir faire ou voir, jamais l'apparence de l'écran (principes § 7.4). -->

### IR-1 — <Titre court>

- **Statut** : Proposé
- **Exigence** : <Tant que / Quand …, l'utilisateur doit pouvoir …>
- **Critère de conformité** : <condition vérifiable par un test de parcours>
- **Exemples** :
  - IR-1.E1 (nominal) — Étant donné …, quand …, alors …
  - IR-1.E2 (limite) — Étant donné …, quand …, alors …
- **Source** :
- **Justification** :
- **Priorité** :
- **Cas d'utilisation** : UC-n

## 7. Critères d'acceptation

<!-- Chaque critère contient exactement un scénario, en Gherkin anglais quelle que soit la langue des
     livrables (règle d'or 13), étiqueté de son propre identifiant. Sous-ensemble : des étiquettes, une
     ligne Scenario, puis des étapes Given, When, Then, And, But, avec tableaux et textes entre """.
     Les fichiers de scénarios du projet portent les mêmes étapes, mot pour mot. -->

### AC-1 — <Titre court>

- **Statut** : Proposé
- **Vérifie** : UC-n, BR-n

```gherkin
@AC-1
Scenario: <title>
  Given …
  When …
  Then …
```

## 8. Compléments

### 8.1 Cycles de vie des objets métier

```mermaid
stateDiagram-v2
    [*] --> State1
    State1 --> State2 : event
```

### 8.2 Matrice rôle × action

| Action | Rôle A | Rôle B |
|---|---|---|
| | ✓ | — |

### 8.3 Notifications

| Événement déclencheur | Destinataire | Canal | Contenu | Règle |
|---|---|---|---|---|

### 8.4 Parcours utilisateur

<!-- Enchaînement des activités de chaque groupe d'utilisateurs. Les écrans et leurs
     schémas se conçoivent en phase 5 (05-interaction.md). -->

| Groupe d'utilisateurs | Activités, dans l'ordre | Cas d'utilisation (UC) |
|---|---|---|

### 8.5 Reprise de données

<!-- Si l'existant contient des données à reprendre : sources, règles de transformation. -->
