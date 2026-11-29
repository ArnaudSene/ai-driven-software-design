# 03 — Quality requirements — Court booking

| Status | Version | Date | Gate |
|---|---|---|---|
| Approved | 1.0 | 2026-01-20 | G3: 2026-01-20 |

## 1. Load profile and data volumes

| Quantity | Today | In 1 year | In 3 years | Source |
|---|---|---|---|---|
| Registered users | 300 | 350 | 400 | SH-2 |
| Concurrent active users at peak | 20 | 30 | 40 | SH-2 |

## 2. Coverage of the quality characteristics

| Characteristic | Scenarios | Or "not applicable", with rationale |
|---|---|---|
| Functional suitability | | Covered by the business rules of `02-functional-requirements.md` |
| Performance efficiency | QS-1 | |
| Compatibility | | Not applicable: no other system |
| Interaction capability | QS-2 | |
| Reliability | | Not applicable: the desk takes over when the service is down |
| Security | | Members sign in with the club's account |
| Maintainability | | One developer, no specific need |
| Flexibility | | Not applicable |
| Safety | | Not applicable |

## 3. Quality scenarios

### QS-1 — Fast confirmation

- **Status**: Approved
- **Characteristic**: Performance efficiency › time behaviour
- **Source**: a member
- **Stimulus**: books a court
- **Environment**: Saturday morning peak
- **Artifact**: the booking service
- **Response**: the booking is confirmed
- **Response measure**: 95 % of confirmations in less than [threshold to be set] seconds
- **Rationale**: a slow answer makes members call the desk again.
- **Priority**: Must
- **Links**: BO-2, C-1
- **OD** (open decision): OD-2

### QS-2 — First booking without help

- **Status**: Approved
- **Characteristic**: Interaction capability › learnability
- **Source**: a new member
- **Stimulus**: books for the first time
- **Environment**: on a phone
- **Artifact**: the booking journey
- **Response**: the booking is done without help
- **Response measure**:
- **Rationale**: members who need help call the desk.
- **Priority**: Should
- **Links**: BO-2, IR-1

## 4. Utility tree

| Scenario (QS) | Business importance (H/M/L) | Technical difficulty (H/M/L) | Architecturally significant |
|---|---|---|---|
| QS-1 | H | M | Yes |
| QS-2 | M | L | No |
