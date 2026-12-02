# Contrat de spec

| Clé | Valeur |
|---|---|
| Statut | Normatif — s'applique à tout livrable qu'un outil lit |
| Lecteurs | Agents orchestrateur et spécialistes, relecteur critique, auteurs d'outils qui lisent une conception |
| À charger | Pour écrire ou vérifier un livrable des phases 1 à 3, `STATE.md`, `traceability.md` ou un registre de décision d'architecture (ADR, Architecture Decision Record) |
| Données | [`spec-contract.json`](../../docs/spec-contract.json) : vocabulaire, schéma de chaque élément, catalogue des règles |
| Validateur | [`scripts/check_design.py`](../../scripts/check_design.py) |

---

## 1. But

Les livrables du guide sont écrits en Markdown pour un humain, le décideur. Le contrat de spec fixe leur squelette pour qu'un outil puisse les lire aussi, sans IA (intelligence artificielle) et sans deviner :

- où chaque élément est défini, et comment s'écrivent son identifiant, son statut, ses champs et ses liens ;
- quelles règles de la méthode une machine peut vérifier, et à partir de quelle gate elles bloquent ;
- comment s'écrit un critère d'acceptation pour qu'un outil de BDD (Behavior-Driven Development, développement piloté par le comportement) l'exécute tel quel.

La règle qui guide le contrat : **ce qui peut devenir une vérification déterministe le devient ; la prose ne reste que pour ce qui demande du jugement.** Le squelette est strict, et la prose libre reste permise autour : dans une cellule après sa valeur fermée, dans un champ après son premier mot, dans les paragraphes entre les éléments.

Le contrat appartient au guide. Il ne nomme aucun outil, aucun orchestrateur et aucun cadriciel de BDD : un projet choisit les siens, et tout outil peut lire une conception qui suit le contrat. Le validateur de référence, `scripts/check_design.py`, n'utilise que la bibliothèque standard de Python.

## 2. Version

1. Un projet déclare la version du contrat que suivent ses livrables dans `design.config.yaml` : `spec_format: 1`. Ce nombre est la version **majeure**. Un outil **doit** refuser une conception dont il ne connaît pas le `spec_format`, ou qui n'en déclare aucun.
2. Le guide numérote le contrat `majeure.mineure` (`contract_version` dans `spec-contract.json` ; version 1.1 aujourd'hui).
3. Dans une même version majeure, un consommateur peut compter sur ce qui suit :
   - **Grammaire** : les lieux de définition, les libellés de champs, les en-têtes de colonnes, les valeurs fermées du vocabulaire et le sous-ensemble de Gherkin ne sont ni retirés ni renommés.
   - **Codes** : les codes de règle et les codes de sortie du validateur ne sont ni retirés ni renommés.
   - **Sortie JSON** (JavaScript Object Notation) : ses clés ne sont ni retirées ni renommées. Une nouvelle clé peut apparaître.
   - **Verdicts** : une version mineure ajoute une nouvelle règle comme avertissement. La règle ne devient bloquante qu'à la version majeure suivante. Une exception : une version mineure peut apporter des règles bloquantes pour les gates qu'aucune version antérieure de la même majeure ne vérifiait. Les versions 1.0 et 1.1 vérifient G1 à G3, plus les registres de décision d'architecture (§ 14).

   Un avertissement est rapporté avec la gravité `warning` et ne change jamais le code de sortie. Dans `spec-contract.json`, une règle qui avertit porte `"warning": true`.
4. Retirer ou renommer l'un de ces éléments fait une nouvelle version majeure. Le guide décrit alors la migration depuis la précédente.
5. Un outil fixe la version majeure qu'il lit. Il lit `spec-contract.json` de cette version plutôt que d'en recopier le vocabulaire.

## 3. Où les éléments sont définis

Chaque identifiant est **défini** à un seul endroit, son lieu de définition. Partout ailleurs, il est une **référence** : une référence doit mener à un élément défini (§ 5).

| Préfixe | Lieu de définition | Forme | Gate | Cycle de statut |
|---|---|---|---|---|
| `SH-n` | `01-scoping.md`, tableau sous le titre qui porte `` (`SH-n`) `` | Ligne | G1 | Élément |
| `BO-n` | `01-scoping.md`, tableau sous `` (`BO-n`) `` | Ligne | G1 | Élément |
| `C-n` | `01-scoping.md`, tableau sous `` (`C-n`) `` | Ligne | G1 | Élément |
| `SRC-n` | `STATE.md`, tableau sous `` (`SRC-n`) `` ; `design.config.yaml` ne fait que la déclarer | Ligne | G1 | Source |
| `OD-n` | `STATE.md`, tableau sous `` (`OD-n`) `` | Ligne | G1 | OD (décision ouverte) |
| `H-n` | `STATE.md`, tableau sous `` (`H-n`) `` | Ligne | G1 | Hypothèse |
| `R-n` | `STATE.md`, tableau sous `` (`R-n`) `` | Ligne | G1 | Risque |
| `UC-n` | `02-functional-requirements.md`, titre `### UC-n — Titre` | Bloc | G2 | Élément |
| `BR-n` | `02-functional-requirements.md`, titre `### BR-n — Titre` | Bloc | G2 | Élément |
| `IR-n` | `02-functional-requirements.md`, titre `### IR-n — Titre` | Bloc | G2 | Élément |
| `AC-n` | `02-functional-requirements.md`, titre `### AC-n — Titre` | Bloc | G2 | Élément |
| `QS-n` | `03-quality-requirements.md`, titre `### QS-n — Titre` | Bloc | G3 | Élément |
| `ADR-nnnn` | `adr/ADR-nnnn-titre.md`, un fichier par décision | Fichier | G6 | ADR |

Un bloc est défini dans son livrable : le fichier que nomme le tableau, ou l'une de ses parties (§ 3.1).

L'inventaire des cas d'utilisation de `02-functional-requirements.md` n'est pas une définition : il donne l'identifiant et le titre de chaque cas d'utilisation, et le validateur vérifie qu'il correspond aux blocs. Les titres `### UC-n — …` des phases 5 et 6 sont des références.

Les statuts de chaque cycle sont ceux du [§ 9 des principes](00-principles.md#9-statuts). Le cycle d'une source est : À transposer → Transposée → Archivée.

### 3.1 Parties d'un livrable

Un livrable long peut se découper en parties. À côté de son **fichier d'entrée** `NN-name.md`, le dossier `NN-name/` contient ses **parties** : les fichiers `.md` placés directement dans ce dossier, lus après le fichier d'entrée dans l'ordre alphabétique. Les sous-dossiers ne sont pas lus. Le fichier d'entrée et ses parties forment ensemble le livrable que valide sa gate. Un livrable sans ce dossier se lit comme avant.

1. **Le fichier d'entrée** garde le tableau d'en-tête (statut, version, date, gate), les registres, et tout autre tableau ou liste que le contrat lit hors d'un bloc : l'inventaire des cas d'utilisation de `02-functional-requirements.md`, la liste du hors-périmètre de `01-scoping.md`, et le profil de charge, la couverture qualité et l'arbre d'utilité de `03-quality-requirements.md`.
2. **Le fichier d'entrée liste ses parties** : chaque partie est la cible d'un lien Markdown en ligne, de la forme montrée ci-dessous, hors du code et des commentaires, avec un chemin relatif au fichier d'entrée. Un lien par référence ne liste pas une partie.

   ```markdown
   ## Parties

   - [Réservation](02-functional-requirements/01-reservation.md)
   - [Site](02-functional-requirements/09-site.md)
   ```

   Une partie qu'aucun lien du fichier d'entrée ne nomme est lue quand même, et `part-unlisted` la signale. Un lien vers le dossier qui ne mène à aucune de ses parties est signalé par `part-missing`.
3. **Une partie** contient des blocs (§ 4.1), avec de la prose et des tableaux libres entre eux. Elle n'a pas de tableau d'en-tête : le statut du fichier d'entrée est celui du livrable entier.
4. **Un bloc** peut s'écrire dans le fichier d'entrée ou dans n'importe quelle partie. Le reste du contrat s'applique au livrable entier : chaque identifiant est défini une seule fois sur l'ensemble du fichier d'entrée et de ses parties (`id-duplicate`), et l'inventaire des cas d'utilisation se compare aux cas d'utilisation de toutes les parties. Le format des blocs, les liens, la matrice de `traceability.md` et le traçage des tests par identifiant ne changent pas.

## 4. Écrire un élément

### 4.1 Bloc

```markdown
### BR-7 — Annulation tardive non remboursée

- **Statut** : Validé
- **Règle** : Si un client annule moins de [seuil à fixer] avant le créneau, alors …
- **Exemples** :
  - BR-7.E1 (nominal) — Étant donné …, quand …, alors …
  - BR-7.E2 (limite) — Étant donné …, quand …, alors …
- **Priorité** : Must — une erreur de remboursement est financière et silencieuse (C-4).
- **Cas d'utilisation** : UC-3, UC-8
```

1. Le titre est de niveau 3 : `### X-n — Titre`, avec un tiret cadratin (—) entre l'identifiant et le titre. Le bloc court jusqu'au titre suivant de niveau 3 ou supérieur.
2. Un champ est une ligne `- **Libellé** : valeur` en début de ligne ; en anglais, sans espace avant les deux-points. Une indication entre parenthèses peut suivre le libellé : `- **OD** (décision ouverte) : OD-2`.
3. Une valeur continue sur les lignes suivantes qui sont indentées, ou qui la suivent sans ligne vide. Un champ s'arrête au champ suivant, à un titre, à un bloc de code, ou à une ligne non indentée après une ligne vide.
4. Les libellés forment une liste fermée pour chaque type et chaque langue, que donne `spec-contract.json` et que montrent les gabarits. Un libellé hors de cette liste, ou un champ répété, est une violation. Un champ du type qui manque en est une aussi, sauf pour ceux marqués facultatifs.
5. De la prose libre peut suivre la liste des champs.

### 4.2 Ligne de registre

1. Le titre de la section porte l'ancre du préfixe : `## 5. Registre des décisions ouvertes (`OD-n`)`. Le registre est le premier tableau sous ce titre, avant tout autre titre.
2. Les colonnes sont celles du contrat, dans l'ordre. Une cellule d'en-tête est reconnue par le début de son libellé, et une indication entre parenthèses est ignorée : `Statut (à transposer, transposée, archivée)` est la colonne Statut.
3. La première cellule d'une ligne est l'identifiant, seul. Chaque ligne a autant de cellules que l'en-tête. Une barre `|` dans une cellule s'écrit `\|`.

### 4.3 Valeurs fermées

Un statut, une priorité, un profil ou une décision de gate est une **valeur fermée écrite en tête** de sa cellule ou de son champ. De la prose libre peut la suivre : `Must — une erreur de remboursement est silencieuse`, `Validée (« je valide G1 »)`, `Abandonné (2026-01-08, avec UC-3)`.

1. La comparaison ignore la casse et les espaces répétés. Le français accepte les deux genres : `Validé`, `Validée`.
2. *Remplacé par* nomme son successeur dans la même cellule : `Remplacé par BR-12`.
3. *Must*, *Should*, *Could* et *Won't* s'écrivent en anglais dans toutes les langues.
4. Une valeur est vide quand elle ne contient qu'un tiret, des points de suspension ou un emplacement de gabarit comme `<Titre>`.

## 5. Liens et identifiants

1. **L'élément qui dépend d'un autre le cite** : un cas d'utilisation cite ses objectifs, une règle et une exigence d'interaction citent leurs cas d'utilisation, un critère cite ce qu'il vérifie, un scénario qualité cite ses origines, un ADR cite les exigences qui le motivent. Les liens inverses sont calculés (§ 9), jamais écrits à la main.

   | Élément | Champ de lien | Préfixes acceptés |
   |---|---|---|
   | `UC-n` | Objectifs métier | `BO` |
   | `BR-n`, `IR-n` | Cas d'utilisation | `UC` |
   | `AC-n` | Vérifie | `UC`, `BR`, `IR` |
   | `QS-n` | Liens | `BO`, `C`, `BR`, `IR`, `UC` |
   | `QS-n` | OD (facultatif) | `OD` |
   | `OD-n` | Bloque, Résolution | tous |
   | `ADR-nnnn` | Exigences concernées | `QS`, `C`, `BR`, `IR`, `UC`, `BO`, `T` |
   | `ADR-nnnn` | Remplace, Remplacé par | `ADR` |
   | Gate | OD rattachées | `OD` |

2. Un champ de lien donne ses identifiants un par un. Une plage (`OD-1 à OD-4`) y est une violation ; elle reste permise dans la prose.
3. Tout identifiant cité dans un champ ou une cellule de tableau, lien ou non, doit mener à un élément défini. Un exemple `BR-7.E2` doit exister sous `BR-7`. Les versions 1.0 et 1.1 le vérifient pour les préfixes qu'elles définissent (§ 3) ; `BC`, `T`, `SLO`, `FF` et `INC` sont vérifiés à partir de la version mineure qui les apporte.
4. La grammaire du [§ 8.2 des principes](00-principles.md#82-règles-de-format) vaut : pas de zéro initial, `ADR-nnnn` sur quatre chiffres, `INC-0` seul zéro permis.
5. Un exemple s'écrit `X-n.Ek (nature) — texte`, sous le champ Exemples de son élément. La nature est `nominal`, `limite` ou `échec` ; en anglais, `nominal`, `boundary` ou `failure`.
6. Dans le code, là où un trait d'union n'est pas permis, un identifiant s'écrit avec des tirets bas : `BR_7_E2` dans un nom de test, `AC_11`. Une étiquette Gherkin garde le trait d'union : `@AC-11`.

## 6. Critères d'acceptation

Un `AC-n` est un bloc (§ 4.1) aux champs Statut et Vérifie, suivi d'**exactement un** bloc de code `gherkin` :

````markdown
### AC-11 — Avoir pour une annulation anticipée

- **Statut** : Validé
- **Vérifie** : UC-3, BR-7

```gherkin
@AC-11
Scenario: An early cancellation gives a full credit note
  Given a booking confirmed for March 10 at 14:00
    And it is March 7 at 10:00
  When the customer cancels the booking
  Then a credit note of €45.00 is issued
```
````

1. **Le bloc est la seule version du critère.** Le projet recopie le scénario dans ses propres fichiers de scénarios, que son outil de BDD exécute. La copie doit porter les mêmes étapes, mot pour mot. Le guide ne choisit ni cet outil ni l'endroit où le projet range ses fichiers.
2. **Sous-ensemble.** Des étiquettes, une ligne `Scenario:` (ou `Example:`) avec un titre, puis des étapes `Given`, `When`, `Then`, `And`, `But` ou `*`. Une étape peut porter un tableau de données ou un texte entre `"""`. Les lignes de commentaire (`#`) sont permises. `Feature`, `Background`, `Rule`, `Scenario Outline` et `Examples` ne le sont pas, ni `# language:` : les mots-clés sont anglais (règle d'or 13).
3. **Ordre.** Une fois que `And`, `But` et `*` ont pris le mot-clé qui les précède, les étapes se lisent : des `Given`, puis au moins un `When`, puis au moins un `Then`.
4. **Étiquette.** Le scénario porte son propre identifiant, `@AC-11`. Toute autre étiquette qui est un identifiant est une violation : les liens sont dans le champ Vérifie.
5. **Forme canonique.** C'est sur elle qu'une copie se compare, et c'est elle que la sortie JSON donne pour chaque critère :
   - la liste des étapes, chacune avec son mot-clé tel qu'écrit et son texte, espaces de début et de fin retirés et suites d'espaces réduites à une seule ;
   - pour une étape à tableau, ses lignes, chaque cellule sans ses espaces ;
   - pour une étape à texte, ce texte, sans l'indentation de son `"""` d'ouverture.

   Les lignes vides, les commentaires et le titre du scénario n'en font pas partie. Deux scénarios sont égaux quand leurs formes canoniques sont égales.

## 7. Ce que `STATE.md` expose à un outil

| Partie | Lue par un outil | Contenu |
|---|---|---|
| § 1 Situation | Oui | Les lignes Profil (valeur fermée) et Phase en cours (nombre en tête) |
| § 2 Registre des sources | Oui | Lignes `SRC-n` |
| § 3 Gates | Oui | Une ligne par gate : `Gn`, date `AAAA-MM-JJ`, décision, dérogations, OD rattachées |
| § 4 Questions en attente | Non | Prose libre |
| § 5, § 6, § 7 Registres | Oui | Lignes `OD-n`, `H-n`, `R-n` |
| § 8 Journal | Les références seulement | Chaque identifiant cité doit exister. Un seuil à fixer (§ 8 de cette fiche) y est permis |

Lignes de gate :

1. **Décision** : le mot de validation (`Validée` ; `Approved` en anglais) en tête, puis de la prose libre. Une cellule vide veut dire que la gate n'est pas franchie. Tout autre mot est une violation.
2. **Date** : obligatoire dès que la gate est validée.
3. **Dérogations** : `Aucune`, ou des entrées `<ID>[ <règle>] : <raison>`, séparées par `;`. `QS-4 : mesure reportée` déroge à toutes les règles de la gate pour `QS-4`, alors que `QS-4 qs-measure : mesure reportée` ne déroge qu'à cette règle.

## 8. Seuils à fixer

1. Le marqueur s'écrit `[seuil à fixer]`, ou `[seuil à fixer : indice]`. En anglais, il s'écrit `[threshold to be set]`, ou `[threshold to be set: hint]`.
2. Un marqueur dans un élément est rattaché quand une OD ouverte est citée dans cet élément, ou quand une OD ouverte nomme l'élément dans sa colonne Bloque. Un marqueur dans une autre ligne de tableau est rattaché quand cette ligne cite une OD ouverte.
3. Trois endroits en sont exemptés : les lignes du registre des OD, le journal, et la prose hors de tout élément et de tout tableau.
4. L'OD doit être ouverte. Son responsable et son échéance sont des colonnes obligatoires (`field-empty`).

## 9. Traçabilité

`traceability.md` a un **bloc généré** entre `<!-- spec-contract:matrix:begin 1.1 -->` et `<!-- spec-contract:matrix:end -->`. Le marqueur de début porte la version du contrat qui a généré le bloc. Le validateur le calcule à partir des liens des éléments, et l'écrit avec `--write-matrix`. Le bloc contient :

- les cas d'utilisation, avec leurs objectifs, leurs règles, leurs critères et leurs exigences d'interaction ;
- les règles et les exigences d'interaction, avec leurs cas d'utilisation, leurs exemples et leurs critères ;
- les scénarios qualité, avec leurs origines et leurs ADR ;
- les orphelins : les éléments à qui manque un lien qu'ils devraient avoir.

Le bloc ne se modifie jamais à la main. Le validateur échoue tant que le bloc est en retard. Un bloc qui ne diffère que par la version de son marqueur de début est à jour. Un bloc généré par une autre version du contrat et dont le contenu diffère ne lève qu'un avertissement : une version mineure peut en changer la disposition, et il suffit de le régénérer.

Le reste du fichier s'écrit à la main : les menaces (jusqu'à ce que la phase 9 entre au contrat), la correspondance des sources transposées ([§ 16.2 des principes](00-principles.md#162-transposition)), et la décision prise pour chaque orphelin. Les tests se tracent dans le code, par l'identifiant que chaque test cite.

## 10. Règles

Une règle est soit vérifiée **toujours**, parce qu'elle porte sur la forme, soit **rattachée à une gate**. Une règle rattachée à une gate est bloquante dès que cette gate est enregistrée comme validée, ou quand on demande au validateur si la gate peut être franchie (`--gate Gn`, qui couvre aussi les gates d'avant). Jusque-là, ce qu'elle trouve est rapporté *en attente* (`pending`). « De l'élément » désigne la gate de l'élément concerné (§ 3). En profil allégé ([§ 10 des principes](00-principles.md#10-profils-de-projet-proportionnalité) : *Prototype*, toute gate sauf G12), seules les règles marquées ★ s'appliquent. Une dérogation fait passer un constat *dérogé* (`waived`) ; les constats dérogés restent listés.

| Code | Gate | ★ | Ce qui échoue |
|---|---|---|---|
| `file-missing` | — | ★ | `STATE.md`, `traceability.md` ou le livrable d'une gate validée manque |
| `part-missing` | — | ★ | Le fichier d'entrée d'un livrable a un lien vers une partie qui n'est pas un fichier `.md` placé directement dans son dossier (un avertissement jusqu'à `spec_format` 2) |
| `part-unlisted` | — | ★ | Une partie d'un livrable n'a pas de lien dans son fichier d'entrée (un avertissement jusqu'à `spec_format` 2) |
| `table-malformed` | — | ★ | Un registre manque, ou son en-tête ou le nombre de cellules d'une ligne n'est pas celui du contrat |
| `id-malformed` | — | ★ | Un identifiant enfreint la grammaire (§ 5.4), ou un champ de lien contient un préfixe inconnu |
| `id-duplicate` | — | ★ | Un identifiant est défini deux fois |
| `status-invalid` | — | ★ | Un statut ou une priorité manque ou sort de son vocabulaire |
| `field-missing` | — | ★ | Un champ du type de l'élément est absent de son bloc |
| `field-unknown` | — | ★ | Un bloc porte un libellé que son type n'a pas, ou deux fois un champ |
| `link-dangling` | — | ★ | Un identifiant est cité mais défini nulle part |
| `link-wrong-type` | — | ★ | Un champ de lien cite un préfixe qu'il n'accepte pas |
| `link-range` | — | ★ | Un champ de lien abrège une liste en plage |
| `example-malformed` | — | ★ | Un exemple enfreint sa grammaire, est rangé sous un autre élément, ou est numéroté deux fois |
| `gherkin-invalid` | — | ★ | Un critère ne contient pas exactement un scénario valide, en anglais, étiqueté de son identifiant |
| `approved-without-gate` | — | ★ | Un élément ou un livrable est validé alors que sa gate ne l'est pas |
| `gate-record-invalid` | — | ★ | Une ligne de gate porte une décision inconnue, une validation sans date ou une dérogation mal formée |
| `adr-invalid` | — | ★ | Le nom de fichier, le titre, l'en-tête ou le remplacement d'un ADR est incohérent, ou un ADR accepté n'a ni décideur ni date |
| `uc-inventory-mismatch` | — | ★ | L'inventaire ne donne pas exactement les cas d'utilisation définis, avec leurs titres |
| `source-undeclared` | — | ★ | Une source de `design.config.yaml` manque au registre des sources |
| `matrix-stale` | — | ★ | Le bloc généré de `traceability.md` manque ou est en retard |
| `threshold-has-od` | de l'élément | ★ | Un seuil à fixer n'est pas rattaché à une OD ouverte (§ 8) |
| `field-empty` | de l'élément | | Un champ ou une colonne obligatoire d'un élément qui n'est ni abandonné, ni remplacé, ni caduc, ni *Won't* est vide |
| `bo-measurable` | G1 | ★ | Un objectif n'a pas son indicateur, sa cible ou son échéance |
| `out-of-scope-listed` | G1 | ★ | La liste hors périmètre a moins de trois éléments |
| `profile-chosen` | G1 | ★ | `STATE.md` ne nomme aucun profil choisi |
| `uc-has-bo` | G2 | ★ | Un cas d'utilisation ne cite aucun objectif actif |
| `uc-has-ac` | G2 | ★ | Un cas d'utilisation construit (pas *Won't*) n'a aucun critère ; en profil allégé, les cas *Must* seulement |
| `ac-cites-uc` | G2 | ★ | Un critère ne vérifie aucun cas d'utilisation |
| `ir-has-uc` | G2 | ★ | Une exigence d'interaction ne cite aucun cas d'utilisation |
| `br-must-complete` | G2 | ★ | Il manque à une règle *Must* un champ, un exemple nominal, ou un exemple limite ou d'échec |
| `load-profile` | G3 | ★ | Une cellule du profil de charge est vide |
| `qs-measure` | G3 | ★ | Un scénario qualité n'a pas de mesure de la réponse |
| `qs-significance` | G3 | ★ | Un scénario qualité n'a pas de ligne dans l'arbre d'utilité qui dit s'il est significatif pour l'architecture |
| `quality-characteristics` | G3 | | L'une des neuf caractéristiques de qualité n'a ni scénario ni justification |
| `adr-cites-requirement` | G6 | ★ | Un ADR actif ne cite aucun `QS-n`, `C-n` ou `BR-n` qui le motive |

La liste de contrôle de chaque phase marque chaque item *machine*, avec le code de la règle qui le vérifie, ou *jugement*. Certains items portent les deux marques : la machine vérifie la forme, et le jugement vérifie le sens.

## 11. Le validateur

```
python3 scripts/check_design.py --project PROJECT_DIR [--gate Gn] [--format human|json] [--pending] [--write-matrix]
python3 scripts/check_design.py DESIGN_DIR --config FICHIER [mêmes options]
```

1. **Configuration.** Avec `--project`, le validateur lit `PROJECT_DIR/design.config.yaml` et trouve `DESIGN_DIR` par `output_dir`. Sinon, il prend `DESIGN_DIR` et `--config`.
2. **Lecture.** Il ne lit que les lignes `clé: valeur` non indentées de la configuration et l'`id` de chaque source : le reste du fichier peut contenir n'importe quel YAML (YAML Ain't Markup Language).
3. **Sorties.**
   - **Sortie humaine** (par défaut) : une ligne par constat, `fichier:ligne: gravité [règle gate] message`, puis un résumé. La gravité est `blocking`, `warning`, `waived` ou `pending`. Les constats en attente sont listés avec `--pending`.
   - **Sortie JSON** (`--format json`) : toujours produite, erreurs comprises. Elle contient la version, le verdict, le code de sortie, le profil, la phase en cours, les gates et leurs dérogations, les constats (règle, gravité, gate, élément, fichier, ligne, message) et les éléments. Chaque élément vient avec ses champs canoniques, ses liens, ses exemples et, pour un critère, la forme canonique de son scénario.
4. **Emplacements.** Le fichier d'un constat ou d'un élément est son chemin relatif à `DESIGN_DIR`, et sa ligne est la ligne dans ce fichier. Dans une partie, le chemin nomme la partie : `02-functional-requirements/09-site.md`.

| Code de sortie | Sens |
|---|---|
| 0 | Valide : aucun constat bloquant (des avertissements, des constats dérogés ou en attente peuvent rester) |
| 1 | Invalide : au moins un constat bloquant |
| 2 | Erreur d'entrée : répertoire, configuration ou contrat illisible, langue inconnue |
| 3 | Erreur de format : pas de `spec_format`, ou un `spec_format` que ce validateur ne lit pas |

Les fixtures `scripts/tests/fixtures/valid-en` et `valid-fr` passent, de même que `valid-parts-en` et `valid-parts-fr`, les mêmes conceptions dont les exigences fonctionnelles sont découpées en parties. Leurs sorties JSON attendues (`*.expected.json`) donnent le résultat à reproduire. Les conceptions invalides sont dans `scripts/tests/fixtures/mutations.json` : chaque cas modifie une copie de `valid-en`, ou de la fixture qu'il nomme, et nomme la règle qui doit alors échouer, avec sa gravité ; certains cas donnent aussi le fichier et la ligne du constat. Chaque règle du catalogue a au moins un tel cas, avec la gravité du catalogue. Ensemble, ces fichiers forment la suite de conformité contre laquelle une autre implémentation du contrat peut se tester. Les tests (`python3 -m unittest discover -s scripts/tests`) les rejouent.

## 12. Ce que le validateur ne prouve pas

Le validateur prouve la **forme**, les **liens** et l'**exécutabilité** : un élément est là où il doit être, porte ses champs, et cite des éléments qui existent ; un critère est un scénario valide sous sa forme canonique.

Il ne prouve **pas** :

- **L'exécution.** Il n'exécute aucun scénario. C'est l'outil de BDD du projet qui l'exécute, et un consommateur qui en vérifie le rapport. La lecture d'un rapport d'exécution pourra venir dans une version mineure, une fois son format vérifié sur de vrais outils.
- **Le sens.** Il ne juge pas si une règle est juste, si un exemple couvre la bonne limite, si une valeur a été inventée, ni si un scénario teste vraiment son critère. Cela reste aux gates, au relecteur critique et au décideur.

Un validateur vert est donc une condition nécessaire d'une gate, jamais une condition suffisante.

## 13. Faire migrer une conception existante

Une conception écrite avant le contrat y passe sans rien renuméroter :

1. Déclarer `spec_format: 1` dans `design.config.yaml`.
2. Mettre les ancres `` (`SH-n`) ``, `` (`BO-n`) `` et `` (`C-n`) `` dans les titres de `01-scoping.md`, et donner à chaque registre les colonnes du contrat, colonne Statut comprise. Déplacer dans cette colonne un statut écrit dans la prose (« *Abandonné le …* »).
3. Réécrire les cas d'utilisation en blocs de champs. Réduire l'inventaire à l'identifiant et au titre. Retirer des cas d'utilisation les liens désormais calculés (règles appliquées, critères).
4. Écrire chaque critère comme un bloc suivi d'un seul scénario étiqueté.
5. Détailler les plages des champs de lien et des lignes de gate.
6. Ajouter le bloc généré à `traceability.md` (`--write-matrix`), et garder les sections écrites à la main.

Une migration de pure forme garde le statut d'un livrable validé, à condition de ne changer le sens d'aucun élément. Par exemple : une colonne ajoutée, un libellé normalisé, un statut déplacé de la prose vers sa colonne. La migration est consignée au journal de `STATE.md`, et le décideur en lit le diff. Un changement de sens suit le [§ 14 des principes](00-principles.md#14-retours-en-arrière-et-gestion-du-changement).

## 14. Périmètre de la version 1.1

La version 1.1 couvre :

- les phases 1 à 3 ;
- `STATE.md` et `traceability.md` ;
- les registres de décision d'architecture.

Elle ajoute à la version 1.0 les parties d'un livrable (§ 3.1), avec les règles `part-missing` et `part-unlisted`.

Les éléments des phases 4 à 12 (`BC-n`, `T-n`, `SLO-n`, `FF-n`, `INC-n`), leurs listes de contrôle et les règles du § 12 qui en ont besoin viennent dans une version mineure ultérieure. Selon la règle du § 2.3, cette version peut apporter des règles bloquantes pour G4 à G12, qu'aucune version antérieure ne vérifiait.
