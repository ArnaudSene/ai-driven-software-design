# Cancellation

## Use case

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

## Acceptance criterion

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
