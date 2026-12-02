# 02 — Functional requirements — Court booking

| Status | Version | Date | Gate |
|---|---|---|---|
| Approved | 1.0 | 2026-01-15 | G2: 2026-01-15 |

## 1. Conventions

Volere framework for the requirements, Example Mapping for the examples.

## 2. Actors

| Actor | Stakeholder | Description |
|---|---|---|
| Member | SH-1 | Books and cancels courts |

## 3. Use case inventory

| Id | Title |
|---|---|
| UC-1 | Book a court |
| UC-2 | Cancel a booking |
| UC-3 | Book a lesson |

## 4. Parts

- [Booking](02-functional-requirements/01-booking.md): UC-1, its rules, its interaction requirement and its criterion.
- [Cancellation](02-functional-requirements/02-cancellation.md): UC-2 and its criterion.

## 5. Lessons, out of this version

### UC-3 — Book a lesson

- **Status**: Approved
- **Primary actor**: Member (SH-1)
- **Goal**: Book a lesson with a coach.
- **Business objectives**: BO-2
- **Preconditions**: —
- **Success guarantees**: —
- **Minimal guarantees**: —
- **Priority**: Won't — lessons stay at the desk in this version.
- **Nominal scenario**: —
- **Extensions**: —

### BR-3 — Lesson price

- **Status**: Abandoned (2026-01-08, with UC-3)
- **Rule**: —
- **Fit criterion**: —
- **Examples**:
- **Source**: SH-2
- **Rationale**: —
- **Priority**: Won't
- **Use cases**: UC-3
