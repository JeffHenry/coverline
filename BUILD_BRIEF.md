# Build brief: IT services app

A FileMaker 26.1 portfolio app for a fictional IT services company. It covers clients, maintenance agreements, support tickets, time and billing. SCHEMA.md in this folder is the source of truth for tables, fields, relationships and business rules.

The developer is a FileMaker expert with 10+ years of experience. Skip basic explanations. Do explain design tradeoffs.

## Working rules

1. Work on one phase at a time. Stop at the end of each phase and wait for approval.
2. Before changing the file, list the exact tables, fields, scripts and layouts you will create or change. Wait for a yes.
3. Ask for a timestamped backup of the .fmp12 file before each batch of changes. Edits are written in place.
4. Use a dry run first where the command supports one.
5. After each batch, read the changes back. Check every calculation: a formula FileMaker cannot resolve may be stored as quoted text without failing.
6. If the kit cannot create something (a relationship, privilege set or value list, for example), say so and give exact manual steps. Do not substitute a workaround.
7. If SCHEMA.md is ambiguous or looks wrong, ask. Do not add tables or fields that are not in it.
8. Never ask for, print or store passwords or API keys. The developer types them into FileMaker or the kit's own prompt.
9. Use fictional data only.

## Scripting standards

- Script names: Module - Action, such as "Time - Approve Entry".
- Pass parameters and results as JSON. Every result has "error" (0 = success) and "message".
- Wrap multi-record writes in Open Transaction and Commit Transaction, and revert on any error.
- Keep logic in scripts without dialogs, so they also run on FileMaker Server. Put dialogs in separate button scripts.
- Set Error Capture is on only where the next step checks the error.
- Do not hard-code IDs, rates or tax values.

## Phase 0: test the kit

Use a scratch file, not the app file. Try to create each of these, then read it back:

- Two tables with a UUID key, a foreign key and a stored calculation
- A relationship with one predicate, then one using = and ≥ together
- A value list, and a calculated value list
- A script with a transaction
- A layout with a portal
- A privilege set with record-level edit limits
- A field annotation

Report a table with the item, whether it worked, and any manual step needed. That table decides who builds what in later phases.

## Phase 1: foundation and clients

Build Staff, Setting, Holiday, Account, Site, Contact and Asset, their relationships, and four privilege sets matching StaffRole. Add list and detail layouts for Account, with portals for sites, contacts and assets.

Done when:

- Every table has the five standard fields from the Conventions section.
- ID cannot be edited in any table.
- A Technician cannot open the Setting record.
- Sample data is loaded: 8 accounts, 12 sites, 25 contacts, 40 assets, 6 staff.

## Phase 2: catalog, plans and agreements

Build CatalogItem, Plan, PlanCoverage, SLATarget, Agreement, AgreementCoverage, AgreementSLA and AgreementPeriod, plus the activation, renewal and cancellation scripts.

Done when:

- Activating an agreement copies its price, coverage and SLA rows, and creates the current month's period.
- Changing the plan's fee afterward leaves the active agreement unchanged.
- A second overlapping agreement for the same account is refused.
- Agreement terms cannot be edited once the status leaves Draft.

## Phase 3: tickets and SLA clock

Build Ticket, TicketNote and StatusHistory, the status rules, and the SLA script. Embedding fields are created now and filled in Phase 6.

Tests, with business hours 8:00 to 17:00, Monday to Friday:

| Case | Expected |
| --- | --- |
| Opened Friday 16:30, 60 business minutes to respond | Monday 8:30 |
| Opened Friday 16:30, 240 business minutes to resolve | Monday 11:30 |
| First case, with Monday a holiday | Tuesday 8:30 |
| Opened Saturday 10:00, 60 minutes, 24x7 clock | Saturday 11:00 |
| New ticket moved straight to Resolved | Refused |
| Account with no agreement | Ticket saved, due times empty |

## Phase 4: time and coverage

Build TimeEntry and the approval script.

Tests, with a 15-minute billing increment and a $150 hourly service:

| Case | Expected |
| --- | --- |
| 50 minutes entered | BilledMinutes = 60 |
| Service marked Covered, 60 minutes | Amount 0, allowance unchanged |
| Service marked Hours, 60 minutes | Amount 0, allowance down 1 hour |
| Service discounted 10%, 120 minutes | Rate $135, Amount $270 |
| Service with no coverage row, 60 minutes | Excluded, Amount $150 |
| Account with no agreement, 60 minutes | No agreement, Amount $150 |

## Phase 5: billing

Build Charge, Invoice, InvoiceLine and Payment, plus the month-end, post, PDF, payment and void scripts. The month-end script must run as a FileMaker Server schedule and from a button. It creates drafts only. A person reviews and posts them.

Done when:

- The test case in SCHEMA.md produces exactly $1,520.00 before tax.
- Running month-end twice for the same month creates no duplicate lines.
- Forcing an error halfway leaves no invoice, no billed time and an open period.
- Voiding an invoice returns its time and charges to Approved and reopens the period.
- Billed time cannot be edited, including from a plain table view.

## Phase 6: AI features

Build KnowledgeArticle and AILog, then ticket triage, similar resolved tickets and client reply drafts.

- Every AI request creates an AILog row, including failures.
- Suggestions never write to a ticket until a technician accepts them.
- AI never decides coverage, rates or invoice amounts.
- The ticket screen stays fully usable when the AI provider is unavailable.
- Embeddings need a provider other than Anthropic. Confirm the choice before building.

## After every phase

1. Run the phase's tests and report expected against actual for each one.
2. Remind the developer to use Save a Copy as XML into /xml and commit it. A .fmp12 file has no readable diff.
3. Add a dated entry to DECISIONS.md: what was built, what the developer changed, and why.
