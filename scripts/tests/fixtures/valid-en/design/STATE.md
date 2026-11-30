# Design state — Court booking

## 1. Situation

| Key | Value |
|---|---|
| Project | Court booking |
| Design directory | `design/` |
| Profile | Product (decision-maker, 2026-01-05) |
| Interaction mode | Workshop |
| Current phase | 4 — Domain modeling |
| Loop step | 1 — Load |
| Next action | Load phase 4 |
| Last updated | 2026-01-20 |

## 2. Source register (`SRC-n`)

| Id | Title | Location | Version read (number, date or commit) | Phases fed | Status (to be transposed, transposed, archived) |
|---|---|---|---|---|---|
| SRC-1 | Club rules, 2026 edition | `club-rules.md` | 2026-01-02 | 1, 2 | Transposed |

## 3. Gates

| Gate | Date | Decision | Waivers | Linked open ODs (open decisions) |
|---|---|---|---|---|
| G1 | 2026-01-10 | Approved ("I approve G1") | None | OD-1 |
| G2 | 2026-01-15 | Approved | None | OD-1 |
| G3 | 2026-01-20 | Approved | QS-2: its measure waits for the first increment | OD-1, OD-2 |
| G4 | | | | |

## 4. Pending questions

1. None.

## 5. Open decision register (`OD-n`)

| Id | Question | Options | Recommendation | Blocks | Owner | Due | Status | Resolution |
|---|---|---|---|---|---|---|---|---|
| OD-1 | Target share of courts booked online | a) [threshold to be set] | Measure first | BO-1 | decision-maker | Phase 3 | Open | |
| OD-2 | Maximum confirmation time | a) to measure on the club's network | a | QS-1 | decision-maker | Phase 6 | Open | |
| OD-3 | Is a booking limit per week needed? | a) yes; b) no | a | BR-2 | decision-maker | Phase 2 | Resolved | → BR-2 (decision-maker, 2026-01-14) |

## 6. Hypothesis register (`H-n`)

| Id | Hypothesis | Source | Planned verification (how, when) | Status |
|---|---|---|---|---|
| H-1 | Members book from a phone | SH-1, interview of 2026-01-04 | Survey before phase 5 | To be verified |

## 7. Risk register (`R-n`)

| Id | Risk | Type (project, technical, debt) | Probability | Impact | Response (avoid, reduce, transfer, accept) | Action | Increment | Status |
|---|---|---|---|---|---|---|---|---|
| R-1 | The club's network is slow at peak hours | technical | Medium | Medium | reduce | measure in phase 6 | | Open |

## 8. Log

| Date | Phase | Event |
|---|---|---|
| 2026-01-04 | 1 | Design initialized. |
| 2026-01-10 | 1 | G1 approved. |
| 2026-01-15 | 2 | G2 approved. |
| 2026-01-20 | 3 | G3 approved, with a waiver on QS-2. |
