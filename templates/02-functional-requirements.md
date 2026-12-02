# 02 — Functional requirements — <Project name>

| Status | Version | Date | Gate |
|---|---|---|---|
| Draft | 0.1 | <YYYY-MM-DD> | G2: — |

## 1. Conventions

Volere framework for the requirements, Example Mapping for the examples. Each rule carries: **Rule**, **Fit criterion**, **Examples**, **Source**, **Rationale**, **Priority**.

A fit criterion must produce a test that fails deterministically. Those awaiting a value from the decision-maker are marked **[threshold to be set]** and attached to an OD (open decision).

Priority: *Must* if relaxing the rule produces an unrecoverable or silent error; *Should* if it produces a costly but visible error; *Could* for comfort; *Won't* for what is excluded from this version.

<!-- A tool reads this file (spec contract, docs/spec-contract.md of the guide). Each element is a
     heading "### X-n — Title" followed by its fields "- **Label**: value"; keep the labels.
     Every element has a Status: Proposed, Approved, Abandoned or Superseded by X-n.
     A link is written by the element that depends on the other: a rule cites its use cases,
     a criterion cites what it verifies; the reverse links are computed in traceability.md. -->

<!-- A long deliverable can be split into parts (spec contract § 3.1): put blocks in files
     `02-functional-requirements/<part>.md`, read in alphabetical order, and list each part
     in this file with a link. This file keeps its header and the use case inventory; a part
     holds blocks and has no header. -->

## 2. Actors

| Actor | Stakeholder | Description |
|---|---|---|
| | SH-n | |

## 3. Use case inventory

<!-- Identifier and title of each use case, in the order of section 4. The tool checks that
     this list matches the use cases defined below. -->

| Id | Title |
|---|---|
| UC-1 | <Title> |

## 4. Use cases

### UC-1 — <Title>

- **Status**: Proposed
- **Primary actor**:
- **Goal**:
- **Business objectives**: BO-n
- **Preconditions**:
- **Success guarantees**:
- **Minimal guarantees**:
- **Priority**:
- **Nominal scenario**:
  1. The actor …
  2. The system …
- **Extensions**:
  - 2a. If …, then the system …

## 5. Business rules

### BR-1 — <Short title>

- **Status**: Proposed
- **Rule**: <a single statement, preferably in the EARS (Easy Approach to Requirements Syntax) format>
- **Fit criterion**: <measurable condition>
- **Examples**:
  - BR-1.E1 (nominal) — Given …, when …, then …
  - BR-1.E2 (boundary) — Given …, when …, then …
- **Source**: <SH-n, document, law, decision-maker on a given date>
- **Rationale**: <why the rule exists>
- **Priority**: <Must / Should / Could / Won't — consequence of relaxing it>
- **Use cases**: UC-n

## 6. Interaction requirements

<!-- For each use case whose actor is human: what the user must
     be able to do or see, never the appearance of the screen (principles § 7.4). -->

### IR-1 — <Short title>

- **Status**: Proposed
- **Requirement**: <While / When …, the user must be able to …>
- **Fit criterion**: <condition verifiable by a journey test>
- **Examples**:
  - IR-1.E1 (nominal) — Given …, when …, then …
  - IR-1.E2 (boundary) — Given …, when …, then …
- **Source**:
- **Rationale**:
- **Priority**:
- **Use cases**: UC-n

## 7. Acceptance criteria

<!-- Each criterion holds exactly one scenario, in English Gherkin whatever the language of the
     deliverables (golden rule 13), tagged with its own identifier. Subset: tags, one
     Scenario line, then Given, When, Then, And, But steps, with tables and """ doc strings.
     The project's scenario files carry the same steps, word for word. -->

### AC-1 — <Short title>

- **Status**: Proposed
- **Verifies**: UC-n, BR-n

```gherkin
@AC-1
Scenario: <title>
  Given …
  When …
  Then …
```

## 8. Supplements

### 8.1 Life cycles of the business objects

```mermaid
stateDiagram-v2
    [*] --> State1
    State1 --> State2 : event
```

### 8.2 Role × action matrix

| Action | Role A | Role B |
|---|---|---|
| | ✓ | — |

### 8.3 Notifications

| Triggering event | Recipient | Channel | Content | Rule |
|---|---|---|---|---|

### 8.4 User journeys

<!-- Sequence of the activities of each user group. The screens and their
     sketches are designed in phase 5 (05-interaction.md). -->

| User group | Activities, in order | Use cases (UC) |
|---|---|---|

### 8.5 Data migration

<!-- If the existing situation holds data to migrate: sources, transformation rules. -->
