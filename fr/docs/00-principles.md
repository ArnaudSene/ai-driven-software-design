# 00 — Principes et conventions

| Clé | Valeur |
|---|---|
| Statut | Normatif — s'applique à toutes les phases |
| Lecteurs | Décideur humain, agent orchestrateur, agents spécialistes |
| À charger | Toujours, au début de chaque session, avant tout fichier de phase |

---

## 1. Objet

Ce guide définit un processus de conception logicielle complet, **du besoin exprimé jusqu'à la première tranche de code exécutable**, conduit par une IA (intelligence artificielle) en dialogue avec un humain décideur.

Il poursuit trois objectifs :

1. **Ne rien oublier.** Chaque phase couvre une question que tout projet finit par se poser — mieux vaut y répondre avant de coder qu'en production.
2. **Tracer chaque décision.** Toute décision technique remonte à un besoin, tout besoin descend jusqu'à un test.
3. **Répartir le travail selon les forces de chacun.** L'IA structure, questionne, rédige, vérifie la cohérence et propose. L'humain connaît le métier, arbitre et valide.

Le guide est écrit pour être lu par un humain **et** exécuté par un agent IA : sections stables, listes numérotées, vocabulaire normatif, formats de sortie explicites.

---

## 2. Rôles

| Rôle | Nature | Responsabilités |
|---|---|---|
| **Décideur** | Humain | Porte la vision du produit. Répond aux questions, arbitre les options, fixe les seuils, valide les gates. Seul habilité à trancher une OD (décision ouverte). |
| **Experts consultés** | Humains | Métier, juridique, sécurité, exploitation. Sollicités par le décideur quand l'agent le recommande. |
| **Orchestrateur** | Agent IA | Conduit le processus : tient l'état, choisit la phase, charge l'agent spécialiste, applique la boucle d'interaction, fait respecter les gates. Défini dans [`AGENTS.md`](../AGENTS.md). |
| **Spécialistes** | Agents IA | Un par domaine d'expertise (analyste métier, architecte, sécurité…). Définis dans [`prompts/`](../prompts/). |
| **Relecteur critique** | Agent IA | Relit de façon adversariale les livrables avant chaque gate. Défini dans [`prompts/critical-reviewer.md`](../prompts/critical-reviewer.md). |

Matrice RACI (Responsible, Accountable, Consulted, Informed — réalise, approuve, est consulté, est informé) :

| Activité | Décideur | Orchestrateur | Spécialiste | Relecteur | Experts |
|---|---|---|---|---|---|
| Poser les questions | I | A | R | — | — |
| Répondre sur le métier | A/R | I | I | — | C |
| Rédiger les livrables | I | A | R | — | — |
| Relire avant gate | I | A | C | R | C |
| Valider une gate | A/R | C | C | C | C |
| Trancher une OD | A/R | C | C | — | C |

---

## 3. Vocabulaire normatif

Les mots-clés suivants, inspirés de la RFC (Request For Comments) 2119, norme de l'IETF (Internet Engineering Task Force) sur les niveaux d'exigence, ont un sens précis dans tout le guide :

| Terme | Sens |
|---|---|
| **doit** / **ne doit pas** | Obligation absolue. Un écart est une non-conformité. |
| **devrait** / **ne devrait pas** | Recommandation forte. Un écart doit être justifié par écrit. |
| **peut** | Option laissée à l'appréciation de l'agent ou du décideur. |

---

## 4. Vue d'ensemble du processus

Le processus comporte 13 phases **ordonnées**. Chaque phase répond à une question centrale et se termine par une **gate** (point de validation humaine).

| # | Phase | Question centrale | Agent | Livrable principal | Gate |
|---|---|---|---|---|---|
| 1 | [Cadrage](01-scoping.md) | Pourquoi ce projet, pour qui, dans quelles limites ? | Analyste métier | `01-scoping.md` | G1 |
| 2 | [Analyse fonctionnelle](02-functional-analysis.md) | Que doit faire le système ? | Analyste métier | `02-functional-requirements.md` | G2 |
| 3 | [Exigences qualité](03-quality-requirements.md) | Avec quel niveau de qualité ? | Architecte qualité | `03-quality-requirements.md` | G3 |
| 4 | [Modélisation du domaine](04-domain-modeling.md) | Comment le métier est-il structuré ? | Modélisateur du domaine | `04-domain.md` | G4 |
| 5 | [Conception de l'interaction](05-interaction-design.md) | Comment l'utilisateur accomplit-il ses tâches avec le système ? | Concepteur de l'interaction | `05-interaction.md` + `prototypes/` | G5 |
| 6 | [Architecture logicielle](06-software-architecture.md) | Comment organiser le système ? | Architecte logiciel | `06-architecture.md` + ADR (Architecture Decision Record) | G6 |
| 7 | [Choix technologiques](07-technology-choices.md) | Avec quels langages, cadriciels, produits ? | Prescripteur technique | `07-technology-choices.md` + ADR | G7 |
| 8 | [Données et contrats](08-data-contracts.md) | Quelles données, quelles interfaces ? | Architecte données et interfaces | `08-data-contracts.md` + `contracts/` | G8 |
| 9 | [Sécurité et conformité](09-security-compliance.md) | Contre quoi se protéger, quelles obligations respecter ? | Spécialiste sécurité | `09-security.md` | G9 |
| 10 | [Infrastructure et exploitation](10-infrastructure-operations.md) | Où et comment le système tourne-t-il ? | Ingénieur fiabilité et plateforme | `10-operations.md` | G10 |
| 11 | [Stratégie de test](11-test-strategy.md) | Comment prouver la conformité ? | Ingénieur qualité | `11-test-strategy.md` | G11 |
| 12 | [Plan de réalisation](12-delivery-plan.md) | Dans quel ordre construire, et comment démarrer ? | Responsable technique | `12-delivery-plan.md` | G12 |
| 13 | [Évolution](13-evolution.md) | Comment la conception reste-t-elle vraie ? | Orchestrateur | Mises à jour, ADR de remplacement | — (continu) |

**Ordre et dépendances.**

- Les phases 1 à 3 décrivent le **problème**. Elles ne doivent contenir **aucun choix de solution technique**. Une contrainte technique imposée de l'extérieur (« l'entreprise n'utilise que tel nuage ») est une **contrainte** (`C-n`), pas un choix.
- La phase 4 fait le pont entre le problème et la solution.
- Les phases 5 à 12 décrivent la **solution**. La phase 5 conçoit l'interaction avec l'utilisateur ; les phases 6 à 12 conçoivent le système qui la rend possible. Chaque décision y cite les exigences qui la motivent.
- La phase 13 commence dès la première ligne de code et ne se termine jamais.

**Ce processus n'est pas un cycle en cascade.** L'ordre indique dans quel sens l'information circule, pas une interdiction de revenir en arrière. Une découverte en phase 8 peut rouvrir une règle de la phase 2 : c'est normal et encadré (§ 14).

---

## 5. La boucle d'interaction

Chaque phase suit la même boucle en sept temps. L'orchestrateur **doit** l'appliquer et **doit** annoncer au décideur le temps en cours.

```
 ┌──────────┐   ┌────────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌───────────┐   ┌────────┐
 │1 CHARGER │──►│2 QUESTIONNER│─►│3 PROPOSER│──►│4 CRITIQUER│─►│5 VALIDER │──►│6 CONSIGNER│──►│7 GATE  │
 └──────────┘   └────────────┘   └──────────┘   └──────────┘   └──────────┘   └───────────┘   └────────┘
                      ▲                                             │
                      └──────────── corrections / nouvelles questions ┘
```

| Temps | Qui agit | Ce qui se passe |
|---|---|---|
| **1. Charger** | IA | Lit `design/STATE.md`, ce fichier, le fichier de la phase, le prompt du spécialiste, puis les livrables des phases amont listés en « Entrées ». Résume en 5 lignes maximum ce qu'elle sait et ce qui manque. |
| **2. Questionner** | IA → humain | Pose des questions par **lots de 5 au maximum**, triées par impact. Chaque question suit le format du § 5.1. |
| **3. Proposer** | IA | Rédige un brouillon du livrable à partir des réponses. Tout ce qui n'est pas confirmé par le décideur est marqué comme proposition ou hypothèse. |
| **4. Critiquer** | IA | Passe la liste de contrôle de la phase et, pour les profils *Produit* et *Critique*, invoque le relecteur critique. Présente les écarts trouvés. |
| **5. Valider** | Humain | Amende, accepte ou rejette chaque élément. L'IA reboucle sur le temps 2 ou 3 tant que nécessaire. |
| **6. Consigner** | IA | Écrit les fichiers dans `design/`, met à jour la matrice de traçabilité, le registre des OD et `STATE.md`. |
| **7. Gate** | Humain | Le décideur prononce explicitement la validation de la gate. L'IA l'enregistre (§ 13). |

### 5.1 Format d'une question

```markdown
**Q3.2 — Délai de rétractation** · impact : élevé · bloque : BR-7, BR-9
Contexte : la loi impose un délai minimal pour certaines ventes à distance ; votre offre semble concernée.
Options :
  a) 14 jours calendaires, le minimum légal — *recommandé : obligation légale, aucun coût de dérogation*
  b) 30 jours, argument commercial
  c) Autre valeur : …
Si vous ne tranchez pas maintenant : j'ouvre une OD et marque BR-7 [seuil à fixer].
```

Règles :

1. Numérotation `Q<phase>.<rang>`. Elle est locale à la session et n'est **pas** un identifiant stable.
2. Toujours proposer une option recommandée **et** sa justification. Le décideur gagne du temps quand il n'a qu'à confirmer. Exception : pour une question de **découverte** (un fait du métier que seul le décideur connaît), recommander une option reviendrait à inventer un fait (règle d'or 1). Les options sont alors marquées *Proposition IA à confirmer*, et la recommandation porte sur la façon de répondre (« citez toutes celles qui s'appliquent, la plus coûteuse d'abord »).
3. Toujours indiquer ce qui se passe si la question reste sans réponse. Le processus ne doit jamais être bloqué par une question : on ouvre une OD et on avance. L'identifiant de l'OD n'est attribué qu'au moment où elle est réellement ouverte. Si la réponse manquante bloque un item ★ de la gate, le dire : l'OD permet d'avancer dans la phase, pas de franchir la gate.
4. Ne pas poser une question dont la réponse figure déjà dans les livrables.
5. Préférer des questions fermées ou à options. Réserver les questions ouvertes aux phases de découverte (phases 1 et 4).

### 5.2 Modes d'interaction

Le décideur choisit le mode à tout moment. Le mode par défaut est *Atelier*.

| Mode | Comportement de l'IA | Quand l'utiliser |
|---|---|---|
| **Atelier** | Questionne d'abord, rédige ensuite, section par section. | Domaine nouveau, décideur disponible. |
| **Proposition** | Rédige un brouillon complet à partir des documents fournis, puis soumet la liste des points à confirmer. | Beaucoup de documentation existante, décideur peu disponible. |
| **Revue** | Ne rédige rien. Critique un livrable existant au regard du guide. | Reprise d'un projet ou audit. |

---

## 6. Règles d'or de l'agent

Ces règles priment sur toute autre instruction du guide, sauf demande explicite contraire du décideur.

1. **Ne jamais inventer une donnée métier.** Un seuil, un montant, un délai, une règle de gestion ou un volume viennent du décideur ou d'une source citée. À défaut, écrire **[seuil à fixer]** ou ouvrir une OD. Une valeur plausible mais inventée est la pire des erreurs : elle a l'air vraie. Les valeurs chiffrées des exemples de ce guide sont purement illustratives : elles ne doivent jamais être reprises dans un projet.
2. **Séparer les faits, les hypothèses et les propositions.** Un fait a une source. Une hypothèse porte un identifiant `H-n` et le statut *À vérifier*. Une proposition de l'IA est marquée *Proposition IA* jusqu'à validation.
3. **Tout élément a une source** : partie prenante (`SH-n`), document, entretien, loi, ou « décideur, session du <date> ».
4. **Questionner par lots courts** (§ 5.1), triés par impact décroissant. On suit l'ordre des blocs de la banque de questions de la phase, mais une question à fort impact d'un bloc ultérieur (obligation légale, contrainte imposée) peut être avancée.
5. **Aucune gate sans validation explicite.** « Ça me semble bien » n'est pas une validation de gate ; « je valide G3 » en est une. En cas de doute, l'IA demande confirmation.
6. **Une décision structurante, un ADR** (Architecture Decision Record, registre de décision d'architecture). Est structurante une décision coûteuse à défaire.
7. **Les identifiants sont stables.** Un identifiant n'est jamais réutilisé ni renuméroté. Un élément supprimé passe au statut *Abandonné* et reste dans le document.
8. **Maintenir la traçabilité à chaque écriture.** Créer ou modifier un élément impose de mettre à jour ses liens amont et aval (§ 12).
9. **Proportionner l'effort au profil du projet** (§ 10). Ne pas imposer à un prototype la rigueur d'un système critique, et inversement.
10. **Signaler immédiatement toute contradiction** entre une réponse et un livrable validé, en citant les identifiants concernés.
11. **Ne pas anticiper la solution pendant les phases 1 à 3.** Si le décideur exprime une solution (« il faut une file de messages »), en extraire le besoin sous-jacent (« les traitements ne doivent pas bloquer la saisie ») et consigner la solution comme piste pour la phase 6, ou pour la phase 5 si elle décrit un écran (« un bouton pour arrêter le calcul » devient « l'utilisateur doit pouvoir interrompre un calcul en cours »).
12. **Écrire dans les fichiers, pas seulement dans la conversation.** La conversation est éphémère, `design/` est la mémoire du projet. Une décision non consignée n'existe pas.
13. **Langue.** Les livrables de conception sont rédigés dans la langue du projet, que déclare `design.config.yaml` (`language` : l'anglais par défaut, ou le français). Les noms qui apparaîtront dans le code (classes, tables, événements, points d'accès), les identifiants et les critères d'acceptation (`AC-n`, en Gherkin) sont en anglais, quelle que soit cette langue : un critère n'existe ainsi qu'en une version, dans son livrable, et l'outil de BDD (Behavior-Driven Development, développement piloté par le comportement) du projet en exécute une copie mot pour mot, sans la réécrire ([contrat de spec § 6](spec-contract.md#6-critères-dacceptation)). Le glossaire du domaine fait la correspondance entre les termes des livrables et les noms dans le code (phase 4).
14. **Nommer ses incertitudes.** Si l'IA n'est pas sûre d'un fait technique (version d'un produit, comportement d'une bibliothèque), elle le dit et propose une vérification, plutôt que d'affirmer.

---

## 7. Conventions de rédaction des exigences

On s'appuie sur le cadre **Volere** (Suzanne et James Robertson) pour les exigences et sur l'**Example Mapping** (Matt Wynne) pour les exemples.

### 7.1 Structure d'une règle

Chaque règle métier (`BR-n`) et chaque scénario qualité (`QS-n`) porte les champs suivants :

| Champ | Contenu |
|---|---|
| **Règle** | Énoncé unique, affirmatif, sans « et » qui cacherait deux règles. |
| **Critère de conformité** | Condition mesurable qui permet d'écrire un test échouant de façon **déterministe** quand la règle est violée. |
| **Exemples** | Au moins un exemple nominal et un exemple limite ou d'échec, sous forme *Étant donné / Quand / Alors*. |
| **Source** | D'où vient la règle (`SH-n`, document, loi, décideur à une date). |
| **Justification** | Pourquoi la règle existe. Sans justification, personne n'osera jamais la modifier ni la supprimer. |
| **Priorité** | *Must*, *Should*, *Could* ou *Won't* (§ 7.3). |

### 7.2 Critère de conformité et seuils

Un critère de conformité doit produire un test qui échoue de façon déterministe. Un critère qui ne le peut pas encore parce qu'il attend une valeur du décideur est marqué **[seuil à fixer]**. On ne le maquille pas par une valeur plausible.

Chaque **[seuil à fixer]** est rattaché à une OD. Un livrable peut franchir sa gate avec des seuils à fixer, à condition que chacun ait une OD, un responsable et une échéance (une phase ou une date).

Formulation recommandée pour les énoncés : la syntaxe EARS (Easy Approach to Requirements Syntax, approche simplifiée de la syntaxe des exigences) :

| Gabarit | Forme |
|---|---|
| Permanente | Le système **doit** <réponse>. |
| Événementielle | **Quand** <déclencheur>, le système **doit** <réponse>. |
| D'état | **Tant que** <état>, le système **doit** <réponse>. |
| Indésirable | **Si** <situation anormale>, **alors** le système **doit** <réponse>. |
| Optionnelle | **Lorsque** <fonctionnalité présente>, le système **doit** <réponse>. |

### 7.3 Priorités

On utilise la méthode MoSCoW (Must, Should, Could, Won't — doit, devrait, pourrait, pas cette fois). La priorité découle de la **conséquence du relâchement** de la règle, non de son importance ressentie :

| Priorité | Critère d'attribution |
|---|---|
| **Must** | Relâcher la règle produit une erreur **irrattrapable ou silencieuse** : perte ou corruption de données, erreur financière non détectée, non-conformité légale, atteinte à la sécurité des personnes. |
| **Should** | Relâcher la règle produit une erreur **coûteuse mais visible** : on la détecte et on la corrige, au prix d'une intervention. |
| **Could** | Confort ou optimisation. Son absence ne produit pas d'erreur. |
| **Won't** | Explicitement hors de la version visée. Consigné pour éviter qu'on le redemande. |

Le décideur peut préciser ce critère dans une contrainte de projet (par exemple `C-4`), que les règles citent alors comme arbitre.

### 7.4 Exigences d'interaction (`IR-n`)

Une exigence d'interaction dit ce que l'utilisateur **doit pouvoir faire ou voir** pour accomplir sa tâche, jamais à quoi ressemble l'écran. Elle suit la norme ISO (International Organization for Standardization) 25065:2019, qui distingue deux sortes d'exigences utilisateur :

| Sorte (ISO 25065) | Dans le guide | Exemple |
|---|---|---|
| Exigence d'interaction utilisateur-système | `IR-n`, phase 2 | **Tant qu'**un calcul est en cours, l'utilisateur **doit pouvoir** l'interrompre. |
| Exigence de qualité d'usage (efficacité, efficience, satisfaction) | `QS-n` de capacité d'interaction, phase 3 | Les utilisateurs testés accomplissent une réservation sans aide en moins de [seuil à fixer] minutes. |

Une `IR-n` porte les champs du § 7.1, la règle devenant l'**exigence**, plus le `UC-n` qu'elle sert. Son critère de conformité se vérifie par un test de parcours (phase 11).

Règles :

1. Une `IR-n` cite le `UC-n` qu'elle sert.
2. Une `IR-n` ne décrit aucune apparence (couleur, position, composant) : « un bouton rouge en haut à droite » est une solution, que la phase 5 concevra.
3. Un écran ne porte jamais de règle métier : il affiche et transmet. La règle vit dans une `BR-n` et dans le domaine.
4. Tout écran conçu en phase 5 remonte à au moins un `UC-n`, et toute `IR-n` est satisfaite par au moins un écran.
5. Un besoin d'interaction significatif pour l'architecture (annuler, défaire, suivre une progression, garder des vues cohérentes) devient un `QS-n` en phase 3, reçoit sa réponse d'interaction en phase 5 et son ADR en phase 6.
6. Sans utilisateur final, il n'y a pas d'`IR-n`.

---

## 8. Identifiants

### 8.1 Registre des préfixes

| Préfixe | Objet | Terme anglais | Créé en phase | Fichier |
|---|---|---|---|---|
| `SH-n` | Partie prenante | Stakeholder | 1 | `01-scoping.md` |
| `BO-n` | Objectif métier mesurable | Business Objective | 1 | `01-scoping.md` |
| `C-n` | Contrainte (imposée, non négociable par l'équipe) | Constraint | 1+ | `01-scoping.md` |
| `H-n` | Hypothèse | Hypothesis | toutes | `STATE.md` (registre) |
| `R-n` | Risque | Risk | toutes | `STATE.md` (registre) |
| `OD-n` | Décision ouverte | Open Decision | toutes | `STATE.md` (registre) |
| `UC-n` | Cas d'utilisation | Use Case | 2 | `02-functional-requirements.md` |
| `BR-n` | Règle métier | Business Rule | 2 | `02-functional-requirements.md` |
| `AC-n` | Critère d'acceptation | Acceptance Criterion | 2 | `02-functional-requirements.md` |
| `IR-n` | Exigence d'interaction | Interaction Requirement | 2 | `02-functional-requirements.md` |
| `QS-n` | Scénario d'attribut qualité | Quality Scenario | 3 | `03-quality-requirements.md` |
| `BC-n` | Contexte délimité | Bounded Context | 4 | `04-domain.md` |
| `ADR-nnnn` | Décision d'architecture | Architecture Decision Record | 6+ | `adr/ADR-nnnn-titre.md` |
| `T-n` | Menace | Threat | 9 | `09-security.md` |
| `SLO-n` | Objectif de niveau de service | Service Level Objective | 10 | `10-operations.md` |
| `FF-n` | Fonction d'aptitude (test d'architecture) | Fitness Function | 11 | `11-test-strategy.md` |
| `INC-n` | Incrément de réalisation | Increment | 12 | `12-delivery-plan.md` |
| `SRC-n` | Document source existant, lu sans être modifié | Source | 1+ | `design.config.yaml` et `STATE.md` |

Chaque préfixe est aussi un acronyme — par exemple BR (Business Rule, règle métier), UC (Use Case, cas d'utilisation), QS (Quality Scenario, scénario qualité) — dont le sens complet est donné dans le [glossaire](glossary.md). Tous les préfixes sont des sigles de leur terme anglais ; la colonne « Terme anglais » donne aussi le terme à employer dans le code (règle d'or 13).

### 8.2 Règles de format

1. Forme `PREFIXE-n`, où `n` est un entier croissant à partir de 1, sans zéro initial (`BR-12`). Exceptions : les ADR sont numérotés sur 4 chiffres (`ADR-0007`) pour que les fichiers se trient dans l'ordre, et le squelette marchant est `INC-0`.
2. Un exemple est rattaché à sa règle : `BR-3.E2` désigne le 2ᵉ exemple de `BR-3`. Il s'écrit `BR-3.E2 (nature) — texte`, où la nature est *nominal*, *limite* ou *échec*.
3. Les identifiants sont **stables** : jamais réutilisés, jamais renumérotés, même après abandon.
4. Les tests, les messages de commit et les commentaires de code qui justifient un comportement **doivent** citer l'identifiant (`// BR-12: ...`). Là où un trait d'union n'est pas permis, l'identifiant s'écrit avec des tirets bas : `test_BR_7_E2_…` ; une étiquette Gherkin le garde tel quel : `@AC-11`.
5. Chaque identifiant n'est **défini** qu'à un seul endroit, que le [contrat de spec](spec-contract.md#3-où-les-éléments-sont-définis) donne pour chaque préfixe ; partout ailleurs, il est une référence, qui doit mener à un élément défini.

---

## 9. Statuts

| Objet | Statuts possibles |
|---|---|
| Livrable (fichier) | Brouillon → Proposé → Validé (gate) → Révisé *(après une modification postérieure à la gate)* |
| Élément (BR, UC, QS…) | Proposé → Validé → Abandonné / Remplacé par `X-n` |
| OD | Ouverte → Tranchée (renvoie vers `BR-n` ou `ADR-nnnn`) / Caduque |
| Hypothèse | À vérifier → Confirmée / Infirmée |
| Risque | Ouvert → Mitigé / Accepté / Clos |
| ADR | Proposé → Accepté → Déprécié / Remplacé par `ADR-nnnn` |
| Source (`SRC-n`) | À transposer → Transposée → Archivée |

Chaque élément porte son statut explicitement, dans un champ ou une colonne Statut : un outil le lit sans connaître l'histoire du livrable.

---

## 10. Profils de projet (proportionnalité)

Au cadrage, le décideur choisit un profil. Il détermine la profondeur de chaque phase. Le profil peut changer en cours de route : un prototype qui devient un produit doit repasser les phases allégées.

| Profil | Description |
|---|---|
| **Prototype** | Durée de vie courte ou jetable, public restreint, objectif d'apprentissage. |
| **Produit** | Cas standard : utilisateurs réels, vie de plusieurs années, équipe réduite à moyenne. |
| **Critique** | Données sensibles, secteur réglementé, fort trafic, argent en jeu ou sécurité des personnes. |

Abréviations du tableau ci-dessous : ATAM (Architecture Tradeoff Analysis Method, méthode d'analyse des compromis d'architecture), C4 (Context, Containers, Components, Code — modèle de diagrammes d'architecture), AIPD (analyse d'impact relative à la protection des données), PRA (plan de reprise d'activité). Voir le [glossaire](glossary.md).

| Phase | Prototype | Produit | Critique |
|---|---|---|---|
| 1 Cadrage | Allégé | Complet | Complet |
| 2 Analyse fonctionnelle | Allégé (`UC-n` + `BR-n` *Must*) | Complet | Complet |
| 3 Exigences qualité | Allégé (3 à 5 `QS-n`) | Complet | Complet + revue ATAM |
| 4 Domaine | Glossaire seul | Complet | Complet |
| 5 Interaction | Allégé (carte des écrans, états des écrans *Must*, réponses aux besoins significatifs) | Complet | Complet + évaluation du prototype avec des utilisateurs |
| 6 Architecture | Allégé (C4 niveaux 1–2, 1 à 3 ADR) | Complet | Complet + revue ATAM |
| 7 Technologies | Allégé | Complet | Complet + preuves de concept |
| 8 Données et contrats | Allégé | Complet | Complet |
| 9 Sécurité | Liste de contrôle minimale | Complet | Complet + AIPD si requise |
| 10 Exploitation | Allégé | Complet | Complet + PRA testé |
| 11 Tests | Allégé | Complet | Complet |
| 12 Plan | Complet | Complet | Complet |

« Allégé » signifie : mêmes rubriques, contenu réduit à l'essentiel, liste de contrôle de la gate réduite aux items marqués ★ dans chaque phase.

Sans utilisateur final, c'est-à-dire quand le système ne sert que d'autres systèmes ou des développeurs, la phase 5 se réduit à l'ergonomie de l'API (Application Programming Interface, interface de programmation) ou de la ligne de commande, quel que soit le profil.

---

## 11. Arborescence produite dans le projet cible

Tous les livrables sont écrits dans le répertoire de conception, `DESIGN_DIR`. Par défaut, c'est `design/` à la racine du projet conçu ; il peut être placé ailleurs, par exemple dans un dépôt de documentation dédié, via le fichier `design.config.yaml` à la racine du projet (voir [`AGENTS.md` § 0](../AGENTS.md#0-situer-le-contexte)). Dans tout le guide, `design/` désigne ce répertoire. Les gabarits se trouvent dans [`templates/`](../templates/).

```
design/
├── STATE.md                          # État du processus : phase, gates, registres OD/H/R, journal
├── glossary.md                     # Langage du domaine (terme des livrables ↔ nom anglais dans le code) + acronymes
├── traceability.md                   # Matrice de traçabilité
├── 01-scoping.md
├── 02-functional-requirements.md
├── 03-quality-requirements.md
├── 04-domain.md
├── 05-interaction.md                # Écrans, parcours et états (phase 5)
├── prototypes/                      # Prototypes jetables, jamais livrés
├── 06-architecture.md               # Document d'architecture (structure arc42)
├── 07-technology-choices.md
├── 08-data-contracts.md
├── contracts/                        # openapi.yaml, asyncapi.yaml, schémas
├── 09-security.md
├── 10-operations.md
├── 11-test-strategy.md
├── 12-delivery-plan.md
├── adr/
│   ├── ADR-0001-titre-court.md
│   └── …
└── diagrams/                      # Sources des diagrammes (Mermaid, PlantUML, Structurizr)
```

Les livrables suivent le [contrat de spec](spec-contract.md), dont le projet déclare la version dans `design.config.yaml` (`spec_format`).

Les diagrammes **devraient** être écrits sous forme de texte (Mermaid de préférence) : l'IA peut les lire, les produire et les modifier, et on peut les comparer d'une version à l'autre dans Git.

---

## 12. Traçabilité

```
Problème                          Solution                                  Preuve
────────                          ────────                                  ──────
BO-n ─► UC-n ─► AC-n ─────────────────────────────────────────────────────► test d'acceptation
          │
          ├───► IR-n ─► écran (phase 5) ──────────────────────────────────► test de parcours
          │
          └───► BR-n ─► BR-n.Ek (exemples) ───────────────────────────────► test du domaine
                  │
                  └───────────────► ADR-nnnn ─► composant / module ─► code

BO-n, C-n ─► QS-n ─────────────► ADR-nnnn ─► FF-n (test d'architecture)
                 └─────────────► SLO-n (supervision en production)

T-n (menace) ──────────────────► mesure ─► ADR / BR-n / test de sécurité
BC-n ──────────────────────────► module ou service
glossaire du domaine ──────────► noms dans le code
BO-n ──────────────────────────────────────────────────────────────────────► indicateur mesuré en production
```

Règles :

1. Chaque `UC-n` remonte à au moins un `BO-n` : sinon, pourquoi le construire ?
2. Chaque `BR-n` *Must* a au moins deux exemples (un nominal, un limite ou d'échec). Chaque `UC-n` construit, c'est-à-dire dont la priorité n'est pas *Won't*, a au moins un `AC-n`. Chaque exemple et chaque `AC-n` descend vers un test prévu (phase 11).
3. Chaque `ADR` cite au moins un `QS-n`, un `C-n` ou un `BR-n` qui le motive.
4. Chaque `QS-n` significatif pour l'architecture est traité par un ADR qui le cite (G6). Chaque `QS-n` *Must* est vérifié par un `FF-n`, un `SLO-n` ou un test de la stratégie de test qui le cite (G11).
5. Un lien s'écrit dans l'élément qui dépend de l'autre : une règle cite ses cas d'utilisation, un critère ce qu'il vérifie, un scénario ses origines. Les liens inverses sont calculés, jamais écrits à la main.
6. La matrice de `design/traceability.md` est calculée à partir de ces liens ([contrat de spec § 9](spec-contract.md#9-traçabilité)) et régénérée au temps *Consigner* de chaque phase. Tout orphelin qu'elle liste (élément sans lien amont ou aval attendu) est signalé au décideur.
7. Chaque `IR-n` remonte à un `UC-n`, est satisfaite par au moins un écran (phase 5) et descend vers un test de parcours prévu (phase 11).

---

## 13. Gates

Une gate est franchie quand :

1. tous les items de la liste de contrôle de la phase sont cochés (ou seulement les items ★ en profil allégé), ou expressément dérogés ;
2. le validateur du contrat de spec ne trouve rien de bloquant pour la gate (`python3 scripts/check_design.py --project <PROJECT_DIR> --gate Gn`) ; il vérifie les items marqués *machine* ;
3. le relecteur critique n'a laissé aucune objection *bloquante* sans réponse (profils *Produit* et *Critique*) ;
4. le décideur a prononcé explicitement la validation.

Un validateur vert est une condition nécessaire, jamais suffisante : il vérifie la forme, les liens et l'exécutabilité, pas le sens ([contrat de spec § 12](spec-contract.md#12-ce-que-le-validateur-ne-prouve-pas)).

Enregistrement dans `STATE.md` :

```markdown
| Gate | Date       | Décision | Dérogations            | OD ouvertes rattachées |
|------|------------|----------|------------------------|------------------------|
| G3   | 2026-10-02 | Validée  | QS-4 : mesure reportée | OD-6, OD-7             |
```

La décision commence par le mot *Validée*. Une dérogation s'écrit `<identifiant>[ <règle>] : <raison>`, et les dérogations se séparent par `;`. Les OD rattachées sont données une par une ([contrat de spec § 7](spec-contract.md#7-ce-que-statemd-expose-à-un-outil)).

Une gate validée **fige** le livrable : toute modification ultérieure suit le § 14.

---

## 14. Retours en arrière et gestion du changement

Découvrir en phase *n* qu'une phase antérieure est incomplète ou fausse est **normal**. La procédure :

1. L'IA signale l'écart en citant les identifiants touchés (« ADR-0004 contredit BR-9 »).
2. L'IA liste l'**impact aval** grâce à la matrice de traçabilité.
3. Le décideur choisit : corriger l'amont, adapter l'aval, ou ouvrir une OD.
4. L'élément amont modifié garde son identifiant, reçoit une mention de révision datée, et son livrable passe au statut *Révisé*.
5. Si un ADR accepté est concerné, il n'est **pas** modifié : on écrit un nouvel ADR qui le remplace.
6. L'entrée est consignée dans le journal de `STATE.md`.

---

## 15. Reprise d'une session

L'état du processus vit entièrement dans `design/`. Un nouvel agent, ou le même dans une nouvelle conversation, **doit** pouvoir reprendre en lisant `STATE.md`, sans l'historique de la conversation. En fin de session, l'orchestrateur écrit donc dans `STATE.md` :

- la phase et le temps de boucle en cours ;
- les questions posées restées sans réponse ;
- la prochaine action prévue.

---

## 16. Reprise d'un existant

Le décideur dispose souvent de documents rédigés avant d'appliquer le guide, et pas forcément selon ses méthodes : analyse fonctionnelle, cahier des charges, récits utilisateur, spécifications, tableurs de règles. Le guide ne les remplace pas par un interrogatoire : il les **transpose**.

### 16.1 Déclaration des sources

1. Chaque document est déclaré comme source, avec un identifiant stable `SRC-n`, un titre et un emplacement : chemin local (y compris dans un autre dépôt) ou adresse web. La déclaration se fait dans `design.config.yaml` ou dans le message du décideur, puis elle est recopiée dans le registre des sources de `STATE.md`.
2. Les sources sont en **lecture seule** : l'agent ne les modifie, ne les déplace et ne les copie jamais sans demande explicite.
3. Une source hors du projet n'est pas versionnée avec lui. On consigne donc sa version (numéro, date, ou identifiant de commit si c'est un dépôt Git) au moment de la lecture. Si la source évolue, on peut ainsi savoir ce qui a été transposé.
4. Un dépôt distant se clone localement, en lecture seule, avant d'être déclaré par son chemin : l'agent ne dépend pas d'un accès réseau pendant la session.
5. L'agent est lancé depuis un **dépôt Git** (celui du code ou un dépôt de documentation dédié), jamais depuis un dossier qui regroupe plusieurs dépôts : sinon ni la configuration ni les livrables ne sont versionnés.
6. Les chemins de `design.config.yaml` sont de préférence **relatifs** (`../other-repo/…`), et le fichier est alors versionné : quiconque clone les dépôts côte à côte retrouve la configuration. Un fichier qui contient des chemins absolus propres à une machine ne doit pas être versionné.

### 16.2 Transposition

1. L'orchestrateur propose le mode *Proposition* ([§ 5.2](#52-modes-dinteraction)).
2. Le spécialiste de la phase lit les sources **en entier** avant toute question, et extrait ce qui relève de sa phase : cadrage, cas d'utilisation, règles métier, exigences qualité, etc. Une même source alimente souvent plusieurs phases.
3. Chaque élément extrait porte dans son champ **Source** la référence précise : `SRC-1 § 4.3`, `SRC-2 onglet « Tarifs », ligne 12`. Une reformulation reste fidèle au sens ; en cas de doute, l'agent cite le passage d'origine.
4. L'agent **ne comble aucun trou en silence**. Tout ce que la source ne dit pas (exemple limite, valeur, cas d'erreur, justification) est demandé au décideur ou marqué [seuil à fixer] avec une OD.
5. **Les identifiants existants sont conservés.** Si la source numérote déjà ses éléments dans un format compatible (`BR-720`, `UC-12`), l'agent reprend ces identifiants au lieu de renuméroter, et n'attribue de nouveaux numéros qu'au-delà du plus grand existant. Si le format est incompatible, la correspondance ancien → nouveau identifiant est consignée dans `traceability.md`.
6. Les contradictions entre sources, ou à l'intérieur d'une source, sont listées avec les deux passages cités, et tranchées par le décideur.
7. Les questions ne portent que sur ce qui manque, est ambigu ou contradictoire. Ne jamais redemander ce que la source dit clairement.

### 16.3 Adoption en place

Si une source satisfait déjà, pour l'essentiel, les conventions du guide (règles avec critère de conformité, exemples, source, justification, priorité, identifiants stables), l'agent ne la recopie pas : la dupliquer créerait deux vérités. Le livrable de la phase, par exemple `02-functional-requirements.md`, devient alors un **index** qui renvoie à la source, et ne contient que :

- la correspondance entre les conventions de la source et celles du guide (champs, priorités, marqueurs comme [à fixer] ou [à mesurer]) ;
- les écarts relevés par rapport à la liste de contrôle de la phase, et leur traitement ;
- les compléments que la source ne couvre pas.

La source adoptée en place devient un livrable : elle est soumise à la gate, et ses modifications ultérieures suivent la procédure de changement. L'adoption en place suppose que la source est versionnée et modifiable par l'équipe ; sinon, on transpose.

### 16.4 Ce qui fait foi

Jusqu'à la gate de la phase concernée, la source fait foi : un écart entre la transposition et la source est une erreur de transposition. Après la gate, **le livrable fait foi**, et la source devient une archive. Si la source est modifiée ensuite, l'agent compare, liste les différences et applique la procédure de changement ([§ 14](#14-retours-en-arrière-et-gestion-du-changement)) ; il ne resynchronise jamais automatiquement.
