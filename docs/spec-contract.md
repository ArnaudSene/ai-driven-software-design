# Spec contract

| Key | Value |
|---|---|
| Status | Normative — applies to every deliverable that a tool reads |
| Readers | Orchestrator and specialist agents, the critical reviewer, authors of tools that read a design |
| To load | When writing or checking a deliverable of phases 1 to 3, `STATE.md`, `traceability.md` or an architecture decision record (ADR) |
| Data | [`spec-contract.json`](spec-contract.json): vocabulary, schema of each element, rule catalog |
| Validator | [`scripts/check_design.py`](../scripts/check_design.py) |

---

## 1. Purpose

The deliverables of the guide are written in Markdown for a human, the decision-maker. The spec contract fixes their skeleton so that a tool can read them too, without an AI (artificial intelligence) and without guessing:

- where each element is defined, and how its identifier, status, fields and links are written;
- which rules of the method a machine can check, and from which gate they block;
- how an acceptance criterion is written so that a BDD (Behavior-Driven Development) tool runs it as it is.

The guiding rule: **what can become a deterministic check becomes one; the prose remains only for what requires judgment.** The skeleton is strict, and free prose is allowed around it: in a cell after its closed value, in a field after its first word, in the paragraphs between elements.

The contract belongs to the guide. It names no tool, no orchestrator and no BDD framework: a project chooses its own, and any tool can read a design that follows the contract. The reference validator, `scripts/check_design.py`, uses the Python standard library only.

## 2. Version

1. A project declares the version of the contract its deliverables follow in `design.config.yaml`: `spec_format: 1`. This number is the **major** version. A tool **must** refuse a design whose `spec_format` it does not know, or that declares none.
2. The guide numbers the contract `major.minor` (`contract_version` in `spec-contract.json`; version 1.1 today).
3. Within a major version, a consumer can rely on the following:
   - **Grammar**: definition sites, field labels, column headers, the closed values of the vocabulary and the Gherkin subset are not removed or renamed.
   - **Codes**: the rule codes and the exit codes of the validator are not removed or renamed.
   - **JSON (JavaScript Object Notation) output**: its keys are not removed or renamed. A new key can appear.
   - **Verdicts**: a minor version adds a new rule as a warning. The rule becomes blocking only at the next major version. One exception: a minor version may bring blocking rules for the gates that no earlier version of the same major version checked. Versions 1.0 and 1.1 check G1 to G3, plus the architecture decision records (§ 14).

   A warning is reported with the severity `warning` and never changes the exit code. In `spec-contract.json`, a rule that warns carries `"warning": true`.
4. Removing or renaming any of these is a new major version. The guide then describes the migration from the previous one.
5. A tool pins the major version it reads. It reads `spec-contract.json` of that version rather than copying its vocabulary.

## 3. Where the elements are defined

Each identifier is **defined** in exactly one place, its definition site. Everywhere else it is a **reference**: a reference must lead to a defined element (§ 5).

| Prefix | Definition site | Form | Gate | Status cycle |
|---|---|---|---|---|
| `SH-n` | `01-scoping.md`, table under the heading that carries `` (`SH-n`) `` | Row | G1 | Element |
| `BO-n` | `01-scoping.md`, table under `` (`BO-n`) `` | Row | G1 | Element |
| `C-n` | `01-scoping.md`, table under `` (`C-n`) `` | Row | G1 | Element |
| `SRC-n` | `STATE.md`, table under `` (`SRC-n`) ``; `design.config.yaml` only declares it | Row | G1 | Source |
| `OD-n` | `STATE.md`, table under `` (`OD-n`) `` | Row | G1 | OD (open decision) |
| `H-n` | `STATE.md`, table under `` (`H-n`) `` | Row | G1 | Hypothesis |
| `R-n` | `STATE.md`, table under `` (`R-n`) `` | Row | G1 | Risk |
| `UC-n` | `02-functional-requirements.md`, heading `### UC-n — Title` | Block | G2 | Element |
| `BR-n` | `02-functional-requirements.md`, heading `### BR-n — Title` | Block | G2 | Element |
| `IR-n` | `02-functional-requirements.md`, heading `### IR-n — Title` | Block | G2 | Element |
| `AC-n` | `02-functional-requirements.md`, heading `### AC-n — Title` | Block | G2 | Element |
| `QS-n` | `03-quality-requirements.md`, heading `### QS-n — Title` | Block | G3 | Element |
| `ADR-nnnn` | `adr/ADR-nnnn-title.md`, one file per decision | File | G6 | ADR |

A block is defined in its deliverable: the file that the table names, or one of its parts (§ 3.1).

The use case inventory of `02-functional-requirements.md` is not a definition: it lists the identifier and the title of each use case, and the validator checks that it matches the blocks. The headings `### UC-n — …` of phases 5 and 6 are references.

The statuses of each cycle are those of [§ 9 of the principles](00-principles.md#9-statuses). The source cycle is: To be transposed → Transposed → Archived.

### 3.1 Parts of a deliverable

A long deliverable can be split into parts. Next to its **entry file** `NN-name.md`, the folder `NN-name/` holds its **parts**: the `.md` files directly in that folder, read after the entry file in alphabetical order. Subfolders are not read. The entry file and its parts together form the deliverable that its gate approves. A deliverable without that folder is read as before.

1. **The entry file** keeps the header table (status, version, date, gate), the registers, and every other table or list that the contract reads outside a block: the use case inventory of `02-functional-requirements.md`, the out-of-scope list of `01-scoping.md`, and the load profile, quality coverage and utility tree of `03-quality-requirements.md`.
2. **The entry file lists its parts**: each part is the target of an inline Markdown link, of the form shown below, outside code and comments, with a path relative to the entry file. A reference-style link does not list a part.

   ```markdown
   ## Parts

   - [Booking](02-functional-requirements/01-booking.md)
   - [Venue](02-functional-requirements/09-venue.md)
   ```

   A part that no link of the entry file names is still read, and `part-unlisted` reports it. A link into the folder that leads to none of its parts is reported by `part-missing`.
3. **A part** holds blocks (§ 4.1), with free prose and tables between them. It has no header table: the status of the entry file is the status of the whole deliverable.
4. **A block** may be written in the entry file or in any part. The rest of the contract applies to the deliverable as a whole: each identifier is defined once across the entry file and all its parts (`id-duplicate`), and the use case inventory is compared with the use cases of every part. The format of the blocks, the links, the matrix of `traceability.md` and the tracing of tests by identifier do not change.

## 4. Writing an element

### 4.1 Block

```markdown
### BR-7 — Late cancellation not refunded

- **Status**: Approved
- **Rule**: If a customer cancels less than [threshold to be set] before the slot, then …
- **Examples**:
  - BR-7.E1 (nominal) — Given …, when …, then …
  - BR-7.E2 (boundary) — Given …, when …, then …
- **Priority**: Must — a refund error is financial and silent (C-4).
- **Use cases**: UC-3, UC-8
```

1. The heading is level 3: `### X-n — Title`, with a dash (—) between the identifier and the title. The block runs to the next heading of level 3 or higher.
2. A field is a line `- **Label**: value` at the start of the line. A French label is followed by ` : `, with a space before the colon. A hint in parentheses may follow the label: `- **OD** (open decision): OD-2`.
3. A value continues on the following lines that are indented, or that follow it without a blank line. A field ends at the next field, at a heading, at a fence, or at a line that is not indented after a blank line.
4. The labels form a closed list for each type and language, given by `spec-contract.json` and shown by the templates. A label outside that list, or a repeated field, is a violation. A field of the type that is missing is a violation too, except for those marked optional.
5. Free prose may follow the list of fields.

### 4.2 Register row

1. The heading of the section carries the anchor of the prefix: `## 5. Open decision register (`OD-n`)`. The register is the first table under that heading, before any other heading.
2. The columns are those of the contract, in order. A header cell is recognized by the start of its label, and a hint in parentheses is ignored: `Status (to be transposed, transposed, archived)` is the Status column.
3. The first cell of a row is the identifier, alone. Each row has as many cells as the header. A `|` inside a cell is written `\|`.

### 4.3 Closed values

A status, a priority, a profile or a gate decision is a **closed value written at the head** of its cell or field. Free prose may follow it: `Must — a refund error is silent`, `Approved ("I approve G1")`, `Abandoned (2026-01-08, with UC-3)`.

1. The comparison ignores case and repeated spaces. French accepts both genders: `Validé`, `Validée`.
2. *Superseded by* names its successor in the same cell: `Superseded by BR-12`.
3. *Must*, *Should*, *Could* and *Won't* are written in English in every language.
4. A value is empty when it holds nothing but a dash, an ellipsis or a template placeholder such as `<Title>`.

## 5. Links and identifiers

1. **The element that depends on another cites it**: a use case cites its objectives, a rule and an interaction requirement cite their use cases, a criterion cites what it verifies, a quality scenario cites its origins, an ADR cites the requirements that motivate it. The reverse links are computed (§ 9), never written by hand.

   | Element | Link field | Accepted prefixes |
   |---|---|---|
   | `UC-n` | Business objectives | `BO` |
   | `BR-n`, `IR-n` | Use cases | `UC` |
   | `AC-n` | Verifies | `UC`, `BR`, `IR` |
   | `QS-n` | Links | `BO`, `C`, `BR`, `IR`, `UC` |
   | `QS-n` | OD (optional) | `OD` |
   | `OD-n` | Blocks, Resolution | any |
   | `ADR-nnnn` | Requirements concerned | `QS`, `C`, `BR`, `IR`, `UC`, `BO`, `T` |
   | `ADR-nnnn` | Supersedes, Superseded by | `ADR` |
   | Gate | Linked open ODs | `OD` |

2. A link field lists its identifiers one by one. A range (`OD-1 to OD-4`) is a violation there; it stays allowed in prose.
3. Every identifier cited in a field or a table cell, link or not, must lead to a defined element. An example `BR-7.E2` must exist under `BR-7`. Versions 1.0 and 1.1 check this for the prefixes they define (§ 3); `BC`, `T`, `SLO`, `FF` and `INC` are checked from the minor version that brings them.
4. The grammar of [§ 8.2 of the principles](00-principles.md#82-format-rules) holds: no leading zero, `ADR-nnnn` on four digits, `INC-0` as the only zero.
5. An example reads `X-n.Ek (kind) — text`, under the field Examples of its element. The kind is `nominal`, `boundary` or `failure`; in French, `nominal`, `limite` or `échec`.
6. In the code, where a hyphen is not allowed, an identifier is written with underscores: `BR_7_E2` in a test name, `AC_11`. A Gherkin tag keeps the hyphen: `@AC-11`.

## 6. Acceptance criteria

An `AC-n` is a block (§ 4.1) with the fields Status and Verifies, followed by **exactly one** fenced `gherkin` block:

````markdown
### AC-11 — Credit note for an early cancellation

- **Status**: Approved
- **Verifies**: UC-3, BR-7

```gherkin
@AC-11
Scenario: An early cancellation gives a full credit note
  Given a booking confirmed for March 10 at 14:00
    And it is March 7 at 10:00
  When the customer cancels the booking
  Then a credit note of €45.00 is issued
```
````

1. **The block is the only version of the criterion.** The project copies the scenario into its own scenario files, which its BDD tool runs. The copy must hold the same steps, word for word. The guide neither chooses that tool nor says where the project keeps its files.
2. **Subset.** Tags, one `Scenario:` (or `Example:`) line with a title, then steps `Given`, `When`, `Then`, `And`, `But` or `*`. A step may carry a data table or a doc string between `"""`. Comment lines (`#`) are allowed. `Feature`, `Background`, `Rule`, `Scenario Outline` and `Examples` are not, and neither is `# language:`: the keywords are English (golden rule 13).
3. **Order.** Once `And`, `But` and `*` take the keyword before them, the steps read: some `Given`, then at least one `When`, then at least one `Then`.
4. **Tag.** The scenario carries its own identifier, `@AC-11`. Any other tag that is an identifier is a violation: the links are in the field Verifies.
5. **Canonical form.** It is what a copy is compared on, and what the JSON output gives for each criterion:
   - the list of the steps, each with its keyword as written and its text, spaces trimmed and runs of spaces collapsed;
   - for a step with a table, its rows, each cell trimmed;
   - for a step with a doc string, its text, with the indentation of its opening `"""` removed.

   Blank lines, comments and the scenario title are not part of it. Two scenarios are equal when their canonical forms are equal.

## 7. What `STATE.md` exposes to a tool

| Part | Read by a tool | Content |
|---|---|---|
| § 1 Situation | Yes | The rows Profile (closed value) and Current phase (leading number) |
| § 2 Source register | Yes | `SRC-n` rows |
| § 3 Gates | Yes | One row per gate: `Gn`, date `YYYY-MM-DD`, decision, waivers, linked open ODs |
| § 4 Pending questions | No | Free prose |
| § 5, § 6, § 7 Registers | Yes | `OD-n`, `H-n`, `R-n` rows |
| § 8 Log | References only | Each identifier cited must exist. A threshold to be set (§ 8 of this sheet) is allowed there |

Gate rows:

1. **Decision**: the approval word (`Approved`; `Validée` in French) at the head, then free prose. An empty cell means the gate is not passed. Any other word is a violation.
2. **Date**: required once the gate is approved.
3. **Waivers**: `None`, or entries `<ID>[ <rule>]: <reason>`, separated by `;`. `QS-4: measure deferred` waives every rule of the gate for `QS-4`, while `QS-4 qs-measure: measure deferred` waives that rule only.

## 8. Thresholds to be set

1. The marker reads `[threshold to be set]`, or `[threshold to be set: hint]`. In French it reads `[seuil à fixer]`, or `[seuil à fixer : indice]`.
2. A marker inside an element is attached when an open OD is cited in that element, or when an open OD names the element in its Blocks column. A marker in another table row is attached when that row cites an open OD.
3. Three places are exempt: the rows of the OD register, the log, and prose outside any element or table.
4. The OD must be open. Its owner and its due date are required columns (`field-empty`).

## 9. Traceability

`traceability.md` has a **generated block** between `<!-- spec-contract:matrix:begin 1.1 -->` and `<!-- spec-contract:matrix:end -->`. The begin marker carries the version of the contract that generated the block. The validator computes it from the links of the elements, and writes it with `--write-matrix`. The block holds:

- the use cases, with their objectives, rules, criteria and interaction requirements;
- the rules and interaction requirements, with their use cases, examples and criteria;
- the quality scenarios, with their origins and their ADRs;
- the orphans: elements that lack a link they should have.

The block is never edited by hand. The validator fails while the block is out of date. A block that differs only by the version of its begin marker is up to date. A block generated under another version of the contract and whose content differs only raises a warning: a minor version may change its layout, and regenerating it is enough.

The rest of the file is written by hand: the threats (until phase 9 enters the contract), the mapping of transposed sources ([§ 16.2 of the principles](00-principles.md#162-transposition)), and the decision taken for each orphan. Tests are traced in the code, by the identifier each test cites.

## 10. Rules

A rule is either **always** checked, because it concerns form, or **tied to a gate**. A rule tied to a gate is blocking once that gate is recorded as approved, or when the validator is asked whether the gate can be passed (`--gate Gn`, which also covers the gates before it). Until then, what it finds is reported as *pending*. "Of the element" means the gate of the element concerned (§ 3). In a light profile ([§ 10 of the principles](00-principles.md#10-project-profiles-proportionality): *Prototype*, every gate but G12), only the rules marked ★ apply. A waiver turns a finding into a *waived* one; waived findings stay listed.

| Code | Gate | ★ | What fails |
|---|---|---|---|
| `file-missing` | — | ★ | `STATE.md`, `traceability.md` or the deliverable of an approved gate is missing |
| `part-missing` | — | ★ | The entry file of a deliverable links to a part that is not a `.md` file directly in its folder (a warning until `spec_format` 2) |
| `part-unlisted` | — | ★ | A part of a deliverable is not linked from its entry file (a warning until `spec_format` 2) |
| `table-malformed` | — | ★ | A register is missing, or its header or the cell count of a row is not the contract's |
| `id-malformed` | — | ★ | An identifier breaks the grammar (§ 5.4), or a link field holds an unknown prefix |
| `id-duplicate` | — | ★ | An identifier is defined twice |
| `status-invalid` | — | ★ | A status or a priority is missing or outside its vocabulary |
| `field-missing` | — | ★ | A field of the element's type is absent from its block |
| `field-unknown` | — | ★ | A block holds a label that its type does not have, or a field twice |
| `link-dangling` | — | ★ | An identifier is cited but defined nowhere |
| `link-wrong-type` | — | ★ | A link field cites a prefix it does not accept |
| `link-range` | — | ★ | A link field abbreviates a list as a range |
| `example-malformed` | — | ★ | An example breaks its grammar, sits under another element, or is numbered twice |
| `gherkin-invalid` | — | ★ | A criterion does not hold exactly one valid English scenario tagged with its identifier |
| `approved-without-gate` | — | ★ | An element or a deliverable is approved while its gate is not |
| `gate-record-invalid` | — | ★ | A gate row has an unknown decision, an approval without a date, or a malformed waiver |
| `adr-invalid` | — | ★ | An ADR's file name, title, header or supersession is inconsistent, or an accepted ADR has no decision-maker or date |
| `uc-inventory-mismatch` | — | ★ | The inventory does not list exactly the use cases defined, with their titles |
| `source-undeclared` | — | ★ | A source of `design.config.yaml` is missing from the source register |
| `matrix-stale` | — | ★ | The generated block of `traceability.md` is missing or out of date |
| `threshold-has-od` | of the element | ★ | A threshold to be set is not attached to an open OD (§ 8) |
| `field-empty` | of the element | | A required field or column of an element that is neither abandoned, superseded, lapsed nor *Won't* is empty |
| `bo-measurable` | G1 | ★ | An objective lacks its indicator, target or deadline |
| `out-of-scope-listed` | G1 | ★ | The out-of-scope list has fewer than three items |
| `profile-chosen` | G1 | ★ | `STATE.md` names no chosen profile |
| `uc-has-bo` | G2 | ★ | A use case cites no active objective |
| `uc-has-ac` | G2 | ★ | A use case that is built (not *Won't*) has no criterion; in a light profile, *Must* use cases only |
| `ac-cites-uc` | G2 | ★ | A criterion verifies no use case |
| `ir-has-uc` | G2 | ★ | An interaction requirement cites no use case |
| `br-must-complete` | G2 | ★ | A *Must* rule lacks a field, a nominal example, or a boundary or failure example |
| `load-profile` | G3 | ★ | A cell of the load profile is empty |
| `qs-measure` | G3 | ★ | A quality scenario has no response measure |
| `qs-significance` | G3 | ★ | A quality scenario has no row in the utility tree saying whether it is architecturally significant |
| `quality-characteristics` | G3 | | One of the nine quality characteristics has neither a scenario nor a rationale |
| `adr-cites-requirement` | G6 | ★ | An active ADR cites no `QS-n`, `C-n` or `BR-n` that motivates it |

The checklist of each phase marks each item *machine*, with the code of the rule that checks it, or *judgment*. Some items are marked both: the machine checks the form, and the judgment checks the meaning.

## 11. The validator

```
python3 scripts/check_design.py --project PROJECT_DIR [--gate Gn] [--format human|json] [--pending] [--write-matrix]
python3 scripts/check_design.py DESIGN_DIR --config FILE [same options]
```

1. **Configuration.** With `--project`, the validator reads `PROJECT_DIR/design.config.yaml` and finds `DESIGN_DIR` through `output_dir`. Otherwise it takes `DESIGN_DIR` and `--config`.
2. **Reading.** It reads only the unindented `key: value` lines of the configuration and the `id` of each source, so the rest of the file may hold any YAML (YAML Ain't Markup Language).
3. **Outputs.**
   - **Human output** (the default): one line per finding, `file:line: severity [rule gate] message`, then a summary. The severity is `blocking`, `warning`, `waived` or `pending`. Pending findings are listed with `--pending`.
   - **JSON output** (`--format json`): always produced, errors included. It holds the version, the verdict, the exit code, the profile, the current phase, the gates and their waivers, the findings (rule, severity, gate, element, file, line, message) and the elements. Each element comes with its canonical fields, its links, its examples and, for a criterion, the canonical form of its scenario.
4. **Places.** The file of a finding or of an element is its path relative to `DESIGN_DIR`, and its line is the line in that file. In a part, the path names the part: `02-functional-requirements/09-venue.md`.

| Exit code | Meaning |
|---|---|
| 0 | Valid: no blocking finding (warning, waived and pending findings may remain) |
| 1 | Invalid: at least one blocking finding |
| 2 | Input error: directory, configuration or contract unreadable, unknown language |
| 3 | Format error: no `spec_format`, or one this validator does not read |

The fixtures `scripts/tests/fixtures/valid-en` and `valid-fr` pass, and so do `valid-parts-en` and `valid-parts-fr`, the same designs with their functional requirements split into parts. Their expected JSON outputs (`*.expected.json`) give the result to reproduce. The invalid designs are in `scripts/tests/fixtures/mutations.json`: each case edits a copy of `valid-en`, or of the fixture it names, and names the rule that must then fail, with its severity; some cases also give the file and the line of the finding. Every rule of the catalog has at least one such case, with the severity of the catalog. Together, these files are the conformance suite against which another implementation of the contract can test itself. The tests (`python3 -m unittest discover -s scripts/tests`) replay them.

## 12. What the validator does not prove

The validator proves **form**, **links** and **executability**: an element is where it must be, carries its fields, and cites elements that exist; a criterion is one valid scenario in canonical form.

It does **not** prove:

- **Execution.** It does not run a scenario. The project's BDD tool runs it, and a consumer checks the report. Reading a run report may come in a minor version, once its format has been verified on real tools.
- **Meaning.** It does not judge whether a rule is right, whether an example covers the right boundary, whether a value was invented, or whether a scenario actually tests its criterion. That stays with the gates, the critical reviewer and the decision-maker.

A green validator is therefore a necessary condition of a gate, never a sufficient one.

## 13. Migrating an existing design

A design written before the contract moves to it without renumbering anything:

1. Declare `spec_format: 1` in `design.config.yaml`.
2. Put the anchors `` (`SH-n`) ``, `` (`BO-n`) `` and `` (`C-n`) `` in the headings of `01-scoping.md`, and give each register the columns of the contract, a Status column included. Move a status written in prose ("*Abandoned on …*") into that column.
3. Rewrite the use cases as blocks of fields. Reduce the inventory to the identifier and the title. Remove from the use cases the links that are now computed (rules applied, criteria).
4. Write each criterion as a block followed by one tagged scenario.
5. Expand the ranges in link fields and gate rows.
6. Add the generated block to `traceability.md` (`--write-matrix`), and keep the hand-written sections.

A migration of pure form keeps the status of an approved deliverable, provided it changes the meaning of no element. Examples: a column added, a label normalized, a status moved from the prose to its column. The migration is recorded in the log of `STATE.md`, and the decision-maker reads its diff. A change of meaning follows [§ 14 of the principles](00-principles.md#14-going-back-and-change-management).

## 14. Scope of version 1.1

Version 1.1 covers:

- phases 1 to 3;
- `STATE.md` and `traceability.md`;
- the architecture decision records.

It adds to version 1.0 the parts of a deliverable (§ 3.1), with the rules `part-missing` and `part-unlisted`.

The elements of phases 4 to 12 (`BC-n`, `T-n`, `SLO-n`, `FF-n`, `INC-n`), their checklists and the rules of § 12 that need them come in a later minor version. Under the rule of § 2.3, that version may bring blocking rules for G4 to G12, which no earlier version checked.
