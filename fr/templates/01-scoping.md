# 01 — Cadrage — <Nom du projet>

| Statut | Version | Date | Gate |
|---|---|---|---|
| Brouillon / Proposé / Validé / Révisé | 0.1 | <AAAA-MM-JJ> | G1 : — |

<!-- Statut du livrable : Brouillon, Proposé, Validé ou Révisé.
     Chaque registre ci-dessous est lu par un outil (contrat de spec) : garder l'ancre `(PRÉFIXE-n)` de son
     titre et ses colonnes ; donner à chaque ligne un statut (Proposé, Validé, Abandonné,
     Remplacé par X-n). -->

## 1. Vision

> **Pour** <public cible> **qui** <besoin ou problème>, **<nom du produit>** est un <catégorie> **qui** <bénéfice clé>. **Contrairement à** <alternative actuelle>, notre produit <différence essentielle>.

**Problème actuel** : <qui le subit, comment il est contourné aujourd'hui, ce que coûte l'inaction>

## 2. Parties prenantes (`SH-n`)

| Id | Partie prenante | Couche (produit, système, organisation, environnement) | Intérêt | Influence | Représentant | Statut |
|---|---|---|---|---|---|---|
| SH-1 | | | | Haute / Moyenne / Basse | | Proposé |

### Contexte d'usage (esquisse)

<!-- Pour chaque groupe d'utilisateurs finaux (ISO (International Organization for Standardization) / IEC (International Electrotechnical Commission) 25063, § 4.2).
     Sans utilisateur final, l'écrire : la phase 5 se réduira à l'ergonomie de l'API (Application Programming Interface) ou de la ligne de commande. -->

| Groupe d'utilisateurs (SH) | Caractéristiques | Objectifs | Tâches principales | Environnement d'usage |
|---|---|---|---|---|
| SH-n | | | | |

## 3. Objectifs métier (`BO-n`)

| Id | Objectif | Indicateur | Valeur de départ | Cible | Échéance | Source | Statut |
|---|---|---|---|---|---|---|---|
| BO-1 | | | [seuil à fixer] | | | | Proposé |

## 4. Périmètre

**Dans le périmètre**
- …

**Hors périmètre** (au moins trois éléments)
- …

**Plus tard**
- …

### Diagramme de contexte métier

```mermaid
flowchart LR
    A1(["Acteur"]) --> S["<Nom du système>"]
    S <--> E1["Système externe"]
```

## 5. Contraintes (`C-n`)

| Id | Contrainte | Type (budget, délai, légal, technique, organisation) | Source | Négociable ? | Statut |
|---|---|---|---|---|---|
| C-1 | | | | Non | Proposé |

## 6. Existant

| Élément existant | Nature (système, données, processus manuel, tableur) | Relation au projet (remplacé, intégré, conservé) | Données à reprendre ? |
|---|---|---|---|
| | | | |

## 7. Hypothèses et risques initiaux

Consignés dans les registres de `STATE.md` : H-1…, R-1…

## 8. Profil du projet

**Profil retenu** : Prototype / Produit / Critique

**Justification** : <sensibilité des données, durée de vie, enjeux financiers ou humains, trafic>

## 9. Pistes de solution exprimées

<!-- Solutions évoquées par les parties prenantes pendant le cadrage : conservées
     ici pour la phase 6, ou pour la phase 5 si elles décrivent un écran, sans valeur
     de décision (règle d'or 11). -->

- …
