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

## 4. Use cases

### UC-1 — Book a court

- **Status**: Approved
- **Primary actor**: Member (SH-1)
- **Goal**: Hold a free court at a chosen hour.
- **Business objectives**: BO-1, BO-2
- **Preconditions**: The member is signed in.
- **Success guarantees**: The court is held for the member.
- **Minimal guarantees**: No court is held twice.
- **Priority**: Must — a double booking is silent until the members meet on the court.
- **Nominal scenario**:
  1. The member picks a free slot.
  2. The system holds the court and confirms.
- **Extensions**:
  - 2a. If the slot was taken in the meantime, then the system says so and shows the free slots.

### UC-2 — Cancel a booking

- **Status**: Approved
- **Primary actor**: Member (SH-1)
- **Goal**: Free a court booked by mistake.
- **Business objectives**: BO-1
- **Preconditions**: The member holds a booking.
- **Success guarantees**: The court is free again.
- **Minimal guarantees**: The booking is either kept or cancelled, never half.
- **Priority**: Should
- **Nominal scenario**:
  1. The member cancels the booking.
  2. The system frees the court.
- **Extensions**:
  - 1a. If the slot has started, then the system refuses.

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

## 5. Business rules

### BR-1 — One court per slot

- **Status**: Approved
- **Rule**: When a member books a slot, the system must refuse it if the court is already held for that slot.
- **Fit criterion**: two bookings of the same court for the same slot never both succeed.
- **Examples**:
  - BR-1.E1 (nominal) — Given court C1 free at 18:00, when Alice books it, then the booking succeeds.
  - BR-1.E2 (boundary) — Given Alice and Bob booking court C1 at 18:00 at the same second, when both requests arrive, then one succeeds and the other is refused.
  - BR-1.E3 (failure) — Given court C1 held by Bob at 18:00, when Alice books it, then the booking is refused.
- **Source**: SRC-1 § 3
- **Rationale**: two members on one court is the complaint the desk hears most.
- **Priority**: Must — a double booking is silent until the members meet on the court.
- **Use cases**: UC-1

### BR-2 — Weekly limit

- **Status**: Approved
- **Rule**: The system must refuse a booking beyond three per member and per week.
- **Fit criterion**: a fourth booking in the same week is refused.
- **Examples**:
  - BR-2.E1 (nominal) — Given Alice with two bookings this week, when she books a third, then it succeeds.
- **Source**: decision-maker, 2026-01-14 (OD-3)
- **Rationale**: courts are scarce at peak hours.
- **Priority**: Should
- **Use cases**: UC-1

### BR-3 — Lesson price

- **Status**: Abandoned (2026-01-08, with UC-3)
- **Rule**: —
- **Fit criterion**: —
- **Examples**:
- **Source**: SH-2
- **Rationale**: —
- **Priority**: Won't
- **Use cases**: UC-3

## 6. Interaction requirements

### IR-1 — See the free slots

- **Status**: Approved
- **Requirement**: When the member opens the booking, the user must be able to see the free slots of the day.
- **Fit criterion**: every free slot of the day is shown.
- **Examples**:
  - IR-1.E1 (nominal) — Given three free slots, when the member opens the booking, then the three slots are shown.
  - IR-1.E2 (boundary) — Given no free slot, when the member opens the booking, then the member is told so.
- **Source**: SH-1
- **Rationale**: a member picks a slot by sight.
- **Priority**: Should
- **Use cases**: UC-1

## 7. Acceptance criteria

### AC-1 — A member books a free court

- **Status**: Approved
- **Verifies**: UC-1, BR-1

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

### AC-2 — A member cancels a booking

- **Status**: Approved
- **Verifies**: UC-2

```gherkin
@AC-2
Scenario: A member cancels a booking
  Given the bookings:
    | member | court | slot             |
    | alice  | C1    | 2026-03-10 18:00 |
  When "alice" cancels her booking of the court "C1"
  Then the court "C1" is free on 2026-03-10 at 18:00
```
