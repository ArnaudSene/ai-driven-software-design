# 01 — Scoping — Court booking

| Status | Version | Date | Gate |
|---|---|---|---|
| Approved | 1.0 | 2026-01-10 | G1: 2026-01-10 |

## 1. Vision

> **For** the members of a tennis club **who** book courts by phone, **Court booking** is a web service **that** shows the free courts and books them at once. **Unlike** the phone line, it works at any hour.

**Current problem**: the desk takes bookings by phone during opening hours only.

## 2. Stakeholders (`SH-n`)

| Id | Stakeholder | Layer (product, system, organization, environment) | Interest | Influence | Representative | Status |
|---|---|---|---|---|---|---|
| SH-1 | Club members | product | Book a court at any hour | Medium | the members' delegate | Approved |
| SH-2 | Club desk | organization | Fewer phone calls | High | the desk manager | Approved |

### Context of use (sketch)

| User group (SH) | Characteristics | Goals | Main tasks | Environment of use |
|---|---|---|---|---|
| SH-1 | Adults, occasional users | Play at a chosen hour | Find a court, book it, cancel | Phone, outdoors |

## 3. Business objectives (`BO-n`)

| Id | Objective | Indicator | Starting value | Target | Deadline | Source | Status |
|---|---|---|---|---|---|---|---|
| BO-1 | Move bookings online | Share of bookings made online | 0 % | [threshold to be set] (OD-1) | End of 2026 | SH-2, interview of 2026-01-04 | Approved |
| BO-2 | Free the desk at peak hours | Phone calls per day at the desk | 40 (SRC-1 § 2) | 10 | End of 2026 | SH-2 | Approved |
| BO-3 | Sell lessons online | — | — | — | — | SH-2 | Abandoned (2026-01-08: out of the first version) |

## 4. Scope

**In scope**
- Booking and cancelling a court.

**Out of scope** (at least three items)
- Paying online.
- Booking lessons.
- Managing tournaments.

**Later**
- A waiting list.

## 5. Constraints (`C-n`)

| Id | Constraint | Type (budget, schedule, legal, technical, organization) | Source | Negotiable? | Status |
|---|---|---|---|---|---|
| C-1 | A booking slot lasts one hour | organization | SRC-1 § 3 | No | Approved |

## 6. Existing situation

| Existing element | Nature (system, data, manual process, spreadsheet) | Relation to the project (replaced, integrated, kept) | Data to migrate? |
|---|---|---|---|
| Paper booking book | manual process | replaced | No |

## 7. Initial hypotheses and risks

Recorded in the registers of `STATE.md`: H-1, R-1.

## 8. Project profile

**Chosen profile**: Product

**Rationale**: real members, a life of several years.
