# 03 — Exigences qualité — Réservation de courts

| Statut | Version | Date | Gate |
|---|---|---|---|
| Validé | 1.0 | 2026-01-20 | G3 : 2026-01-20 |

## 1. Profil de charge et volumétrie

| Grandeur | Aujourd'hui | À 1 an | À 3 ans | Source |
|---|---|---|---|---|
| Utilisateurs inscrits | 300 | 350 | 400 | SH-2 |
| Utilisateurs actifs simultanés au pic | 20 | 30 | 40 | SH-2 |

## 2. Couverture des caractéristiques de qualité

| Caractéristique | Scénarios | Ou « sans objet », avec justification |
|---|---|---|
| Adéquation fonctionnelle | | Couverte par les règles métier de `02-functional-requirements.md` |
| Efficacité de performance | QS-1 | |
| Compatibilité | | Sans objet : aucun autre système |
| Capacité d'interaction | QS-2 | |
| Fiabilité | | Sans objet : l'accueil prend le relais quand le service est arrêté |
| Sécurité | | Les membres se connectent avec le compte du club |
| Maintenabilité | | Un développeur, pas de besoin particulier |
| Flexibilité | | Sans objet |
| Innocuité | | Sans objet |

## 3. Scénarios qualité

### QS-1 — Confirmation rapide

- **Statut** : Validé
- **Caractéristique** : Efficacité de performance › comportement temporel
- **Source** : un membre
- **Stimulus** : réserve un court
- **Environnement** : pointe du samedi matin
- **Artefact** : le service de réservation
- **Réponse** : la réservation est confirmée
- **Mesure de la réponse** : 95 % des confirmations en moins de [seuil à fixer] secondes
- **Justification** : une réponse lente fait rappeler l'accueil.
- **Priorité** : Must
- **Liens** : BO-2, C-1
- **OD** (décision ouverte) : OD-2

### QS-2 — Première réservation sans aide

- **Statut** : Validé
- **Caractéristique** : Capacité d'interaction › facilité d'apprentissage
- **Source** : un nouveau membre
- **Stimulus** : réserve pour la première fois
- **Environnement** : sur un téléphone
- **Artefact** : le parcours de réservation
- **Réponse** : la réservation se fait sans aide
- **Mesure de la réponse** :
- **Justification** : les membres qui ont besoin d'aide appellent l'accueil.
- **Priorité** : Should
- **Liens** : BO-2, IR-1

## 4. Arbre d'utilité

| Scénario (QS) | Importance métier (H/M/B) | Difficulté technique (H/M/B) | Significatif pour l'architecture |
|---|---|---|---|
| QS-1 | H | M | Oui |
| QS-2 | M | B | Non |
