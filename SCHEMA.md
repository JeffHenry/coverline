# IT services app: FileMaker schema

Dec 29, 2026 · @Jeffrey

The schema has 25 tables and targets FileMaker 26.1. Development happens in a local copy, and finished phases deploy to FileMaker Server.

## Conventions

- Every table has ID (Text, auto-enter Get ( UUID ), unique, not modifiable), CreatedAt, CreatedBy, ModifiedAt and ModifiedBy. The lists below leave them out.
- Foreign keys are ID\_ plus the parent table name, stored as Text and indexed.
- Suffix \_c marks an unstored calculation and \_g a global. No suffix means stored.
- A temporary input typed or picked on a card layout is a global on the table its value ends up in, named after the target field plus \_g (Ticket::Resolution\_g feeds Ticket::Resolution). The UI script fills it, reads it and clears it on every way out, whether the user saves or cancels.
- A fixed set of choices is a value list shown as a pop-up or drop-down, never free text. The field that stores the choice validates against the same list where it can.
- Field names avoid bare SQL words such as Date and Order, which keeps ExecuteSQL and Perform SQL Query by Natural Language simple.
- Money is rounded to 2 decimals when it is stored.
- All data is fictional. No table stores client passwords or credentials.

## Clients

Account is the parent of every client-facing record.

### Account

| Field | Type | Notes |
| --- | --- | --- |
| AccountNumber | Text | Serial, A-1001 |
| AccountName | Text | Required |
| AccountStatus | Text | Prospect, Active, On hold, Closed |
| ID\_Staff\_Manager | Text | Account manager |
| ID\_Contact\_Billing | Text | Receives invoices |
| PaymentTermsDays | Number | Default 30 |
| TaxRate | Number | 0.07 = 7% |
| Notes | Text |  |

### Site

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Account | Text | Required |
| SiteName | Text |  |
| Street, City, Region, PostalCode, Country | Text | Five fields |
| IsBillingAddress | Number | Boolean, one per account |
| AccessNotes | Text | Parking, entry hours; no door codes |

### Contact

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Account | Text | Required |
| ID\_Site | Text | Optional |
| FirstName, LastName, JobTitle | Text | Three fields |
| FullName | Text | Stored calculation |
| Email, Phone | Text | Two fields |
| CanApproveCharges | Number | Boolean, checked before billable work |
| IsActive | Number | Boolean, default 1 |

### Asset

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Account, ID\_Site | Text | Account required |
| ID\_Contact | Text | Assigned user, optional |
| ID\_CatalogItem | Text | Set when we sold it |
| AssetTag | Text | Unique |
| AssetType | Text | Workstation, Server, Network, Printer, Software |
| Manufacturer, Model, SerialNumber | Text | Three fields |
| PurchaseDate, WarrantyEndDate | Date | Two fields |
| AssetStatus | Text | In service, In repair, Retired |

## Catalog and plans

These tables are templates. Editing them affects future agreements only.

### CatalogItem

| Field | Type | Notes |
| --- | --- | --- |
| SKU | Text | Unique |
| ItemName, ItemDescription | Text | Two fields |
| ItemType | Text | Product, Service |
| UnitOfMeasure | Text | Each, Hour |
| UnitPrice, UnitCost | Number | Hourly services use price per hour |
| IsTaxable, IsActive | Number | Booleans |

### Plan

| Field | Type | Notes |
| --- | --- | --- |
| PlanName | Text | Essential, Standard, Premium |
| PlanDescription | Text |  |
| MonthlyFee | Number |  |
| IncludedHours | Number | Per calendar month |
| OverageRate | Number | Per hour |
| IsActive | Number | Boolean |

### PlanCoverage

One row per plan and service.

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Plan, ID\_CatalogItem | Text | Unique pair |
| CoverageType | Text | Covered, Hours, Discounted, Excluded |
| DiscountPct | Number | 0.10 = 10%; Discounted only |

### SLATarget

One row per plan and priority.

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Plan | Text |  |
| Priority | Text | Critical, High, Normal, Low |
| ResponseMinutes, ResolutionMinutes | Number |  |
| ClockType | Text | Business, 24x7 |

## Contracts

Activating an agreement copies the plan’s price, coverage and SLA rows, so signed terms stay fixed.

### Agreement

| Field | Type | Notes |
| --- | --- | --- |
| AgreementNumber | Text | Serial, AG-1001 |
| ID\_Account, ID\_Plan | Text | Plan kept for reference only |
| ID\_Agreement\_Prior | Text | Links a renewal to its predecessor |
| AgreementStatus | Text | Draft, Active, Expired, Cancelled |
| StartDate | Date | First of a month |
| EndDate | Date | Last day of a month; empty = open-ended |
| EffectiveEndDate | Date | Stored calculation: EndDate, or 12/31/3999 when empty |
| MonthlyFee, IncludedHours, OverageRate | Number | Copied from Plan, editable in Draft |
| SignedDocument | Container | External secure storage |
| SignedBy | Text |  |
| SignedDate | Date |  |

### AgreementCoverage

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Agreement, ID\_CatalogItem | Text | Unique pair |
| CoverageType, DiscountPct | Text, Number | Copied from PlanCoverage |

### AgreementSLA

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Agreement, Priority | Text | Unique pair |
| ResponseMinutes, ResolutionMinutes | Number | Copied from SLATarget |
| ClockType | Text | Copied from SLATarget |

### AgreementPeriod

One row per agreement per month. It holds the hour balance and is the unit that gets billed.

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Agreement, ID\_Account | Text |  |
| PeriodStart, PeriodEnd | Date | First and last day of the month |
| PeriodStatus | Text | Open, Closed |
| MonthlyFee, IncludedHours, OverageRate | Number | Copied from Agreement when the row is created |
| HoursUsed\_c | Number | Approved and billed time with CoverageResult = Hours; added in Phase 4 with TimeEntry |
| HoursRemaining\_c | Number | Max ( 0 ; IncludedHours - HoursUsed\_c ); added in Phase 4 |
| HoursUsedFinal, OverageHours, OverageAmount | Number | Written when the period closes |
| ID\_Invoice | Text | Written when the period closes |

## Support

Ticket carries the SLA clock and TimeEntry carries the billing result.

### Ticket

| Field | Type | Notes |
| --- | --- | --- |
| TicketNumber | Text | Serial, T-1001 |
| ID\_Account, ID\_Contact | Text | Required |
| ID\_Site, ID\_Asset | Text | Optional |
| ID\_Agreement | Text | Agreement active when opened; empty = none |
| ID\_Staff\_Assigned | Text |  |
| Subject, Description | Text |  |
| Category | Text | Hardware, Software, Network, Email, Security, Access |
| Priority | Text | Critical, High, Normal, Low; auto-enters Normal |
| TicketSource | Text | Phone, Email, Portal, Monitoring |
| TicketStatus | Text | New, Assigned, In progress, Waiting on client, Resolved, Closed; changed by script only |
| TicketStatusNext | Text | Stored calculation: the allowed next statuses; feeds the TicketStatusNext value list |
| TicketStatusNew\_g | Text | Global: the status picked in the pop-up that runs the status change |
| OpenedAt | Timestamp |  |
| ResponseDueAt, ResolutionDueAt | Timestamp | Set by script; empty without an agreement |
| FirstResponseAt, ResolvedAt, ClosedAt | Timestamp |  |
| PausedAt | Timestamp | Set while Waiting on client |
| PausedMinutes | Number | Running total |
| ResponseMet, ResolutionMet | Number | Stored calculations, empty until the event happens |
| Resolution | Text | Required to resolve |
| Resolution\_g | Text | Global: the resolution typed on the Ticket Status Card |
| Search\_g | Text | Global: the Ticket List search box; matched against the number, subject and account name |
| Embedding | Container | Subject, description and resolution |
| EmbeddingModel | Text |  |
| EmbeddedAt | Timestamp | Re-embed when the source text changes later |

### TicketNote

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Ticket | Text |  |
| ID\_Staff, ID\_Contact | Text | Author: one of the two |
| NoteType | Text | Internal, Client reply, Client message |
| NoteBody | Text |  |
| NoteBody\_g | Text | Global: the note or AI reply draft on the Ticket Note Card |
| Attachment | Container | External secure storage |
| ID\_AILog | Text | Set when AI drafted the text |

### TimeEntry

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Ticket, ID\_Account, ID\_Staff | Text | Account copied from Ticket |
| ID\_CatalogItem | Text | Hourly service performed |
| ID\_AgreementPeriod | Text | Set at approval |
| WorkDate | Date |  |
| StartTime, EndTime | Time | Optional |
| Minutes | Number | Actual time |
| WorkSummary | Text | Prints on the invoice |
| EntryStatus | Text | Draft, Submitted, Approved, Billed |
| CoverageResult | Text | Set at approval: Covered, Hours, Discounted, Excluded, No agreement |
| BilledMinutes | Number | Set at approval, rounded up to the billing increment |
| Rate, Amount | Number | Set at approval; 0 for Covered and Hours |
| ID\_Staff\_Approver | Text |  |
| ApprovedAt | Timestamp |  |
| ID\_InvoiceLine | Text | Set when billed directly |

### KnowledgeArticle

| Field | Type | Notes |
| --- | --- | --- |
| ArticleTitle, ArticleBody | Text |  |
| Category | Text | Same list as Ticket |
| ID\_Ticket\_Source | Text | Ticket it came from |
| ID\_Staff\_Author | Text |  |
| ArticleStatus | Text | Draft, Published, Retired |
| Embedding, EmbeddingModel, EmbeddedAt | Container, Text, Timestamp | As on Ticket |

## Billing

Every invoice line records its source: a period, a time entry or a charge.

### Charge

Products and one-off fees waiting to be invoiced.

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Account | Text | Required |
| ID\_Ticket | Text | Optional |
| ID\_CatalogItem | Text |  |
| ChargeDate | Date |  |
| Quantity, UnitPrice | Number | Price copied from CatalogItem |
| Amount | Number | Stored calculation |
| ChargeStatus | Text | Pending, Approved, Billed |
| ID\_InvoiceLine | Text | Set when billed |

### Invoice

| Field | Type | Notes |
| --- | --- | --- |
| InvoiceNumber | Text | Assigned at posting, so deleted drafts leave no gaps |
| ID\_Account | Text |  |
| InvoiceStatus | Text | Draft, Posted, Paid, Void |
| InvoiceDate, DueDate | Date | DueDate = InvoiceDate + PaymentTermsDays |
| BillToName, BillToAddress | Text | Copied at posting |
| SubTotal, TaxTotal, InvoiceTotal | Number | Written by script, fixed at posting |
| AmountPaid\_c, BalanceDue\_c | Number | From Payment |
| InvoicePDF | Container | External secure storage |
| PostedAt, SentAt, VoidedAt | Timestamp |  |
| VoidReason | Text | Required to void |
| VoidReason\_g | Text | Global: the reason typed on the Invoice Void Card |
| MonthEnd\_g | Date | Global: the month picked on the Month End Card (a drop-down calendar) |

### InvoiceLine

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Invoice | Text |  |
| LineNumber | Number |  |
| LineType | Text | Plan fee, Overage, Service, Product |
| ID\_AgreementPeriod, ID\_TimeEntry, ID\_Charge | Text | Exactly one is filled |
| LineDescription | Text |  |
| Quantity, UnitPrice | Number |  |
| LineTotal | Number | Stored calculation, rounded |
| IsTaxable, TaxRate | Number | Copied when the line is created |
| TaxAmount | Number | Stored calculation, rounded |

### Payment

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Invoice | Text | One invoice per payment |
| PaymentDate | Date |  |
| PaymentAmount | Number | Positive, up to the balance due |
| PaymentMethod | Text | Check, ACH, Card |
| ReferenceNumber | Text | Check or confirmation number; never a card number |
| PaymentAmount\_g, PaymentMethod\_g, ReferenceNumber\_g | Number, Text, Text | Globals for the Payment Card; the method is a pop-up on the PaymentMethod list |

## System

StatusHistory and AILog are written by scripts only; users get view access.

### Staff

| Field | Type | Notes |
| --- | --- | --- |
| AccountNameFM | Text | Matches Get ( AccountName ), unique |
| FirstName, LastName, FullName, Email | Text | FullName is a stored calculation |
| StaffRole | Text | Technician, Dispatcher, Billing, Manager |
| Skills | Text | Return-delimited categories |
| IsActive | Number | Boolean |

### StatusHistory

| Field | Type | Notes |
| --- | --- | --- |
| SourceTable, SourceID | Text | Ticket, Agreement, TimeEntry or Invoice |
| FromStatus, ToStatus | Text |  |
| ID\_Staff | Text |  |
| ChangedAt | Timestamp |  |
| ChangeNote | Text |  |
| ChangeNote\_g | Text | Global: the status note or return reason typed on the Ticket Status Card or Time Return Card |

### AILog

| Field | Type | Notes |
| --- | --- | --- |
| ID\_Ticket | Text |  |
| RequestType | Text | Triage, Similar tickets, Reply draft, Embedding |
| Provider, ModelName | Text |  |
| PromptText, ResponseText | Text | ResponseText holds JSON for triage |
| Outcome | Text | Pending, Accepted, Edited, Rejected, Failed |
| FinalText | Text | What the technician kept |
| TokensIn, TokensOut, DurationMs | Number |  |
| ErrorCode | Number |  |
| ID\_Staff\_Reviewer | Text |  |
| ReviewedAt | Timestamp |  |

### Setting

Single record. API keys do not belong here: they are kept in Configuration.

| Field | Type | Notes |
| --- | --- | --- |
| CompanyName, CompanyAddress | Text |  |
| CompanyLogo | Container |  |
| BusinessStart, BusinessEnd | Time | 8:00 to 17:00 |
| WorkDays | Text | Return-delimited day numbers, 2 to 6 = Monday to Friday |
| BillingIncrementMinutes | Number | 15 |
| NextInvoiceNumber | Number | Record is locked while a number is taken |
| AITextProvider, AITextModel | Text | Writes text. Provider from the AITextProvider list (Anthropic), model from AITextModelAnthropic (claude-haiku-5-5, claude-sonnet-5-6, claude-opus-5-6). The provider validates against its list |
| AIEmbeddingProvider, AIEmbeddingModel | Text | Makes embeddings. Provider from the AIEmbeddingProvider list (OpenAI; never Anthropic), model from AIEmbeddingModelOpenAI (text-embedding-3-small, text-embedding-3-large). The provider validates against its list |
| AITextProvider\_g, AITextModel\_g, AIEmbeddingProvider\_g, AIEmbeddingModel\_g | Text | Globals for the AI Setup Card's pop-ups. A provider's model list is named AITextModel or AIEmbeddingModel plus the provider; AI - Save Settings refuses a model outside it |

### Holiday

| Field | Type | Notes |
| --- | --- | --- |
| HolidayDate | Date | Unique |
| HolidayName | Text |  |

### Configuration

Single record, like Setting. Its fields are the left side of filter relationships, such as active staff. Value lists that start from Configuration show nothing without that record. The sample-data script creates it if missing.

| Field | Type | Notes |
| --- | --- | --- |
| True\_g | Number | Global. Set to 1 by the startup script, because a hosted global starts each session with the value saved when the file was last closed locally |
| AITextAPIKey, AIEmbeddingAPIKey | Text | No access in every privilege set. Written only by AI - Save Settings from the AI Setup Card. Setup - Clear Secrets empties both before the file is shared |
| AITextAPIKey\_g, AIEmbeddingAPIKey\_g | Text | Globals for the AI Setup Card, shown as concealed edit boxes. Manager only; cleared on every way out of the card and by Setup - Clear Secrets |

## Relationships

Use anchor-buoy, with one anchor per working layout: ACC, AGR, TKT, TIM, INV, PLN, CHG, INL, KBA (KnowledgeArticle) and AIL (AILog). Table occurrences are named anchor, then table, such as TKT\_Asset.

Plain foreign keys follow the field lists and match ID to ID\_Parent. These relationships need more than one predicate:

| From | To | Match | Purpose |
| --- | --- | --- | --- |
| Ticket | AgreementSLA | ID\_Agreement = ID\_Agreement; Priority = Priority | SLA targets |
| TimeEntry | Agreement | ID\_Account = ID\_Account; WorkDate ≥ StartDate; WorkDate ≤ EffectiveEndDate | Agreement on the work date |
| TimeEntry | AgreementPeriod | ID\_Account = ID\_Account; WorkDate ≥ PeriodStart; WorkDate ≤ PeriodEnd | Hour balance to draw from |
| AgreementPeriod | TimeEntry | ID = ID\_AgreementPeriod | Sum of hours used |
| Ticket | StatusHistory | ID = SourceID | Timeline portal |
| Configuration | Staff | True\_g = IsActive | Active-staff value list |
| PlanCoverage | PlanCoverage | ID\_Plan = ID\_Plan; ID\_CatalogItem = ID\_CatalogItem; ID ≠ ID | Validation: one row per item per plan |
| SLATarget | SLATarget | ID\_Plan = ID\_Plan; Priority = Priority; ID ≠ ID | Validation: one target per priority per plan |
| AgreementCoverage | AgreementCoverage | ID\_Agreement = ID\_Agreement; ID\_CatalogItem = ID\_CatalogItem; ID ≠ ID | Validation: one row per item per agreement |
| AgreementSLA | AgreementSLA | ID\_Agreement = ID\_Agreement; Priority = Priority; ID ≠ ID | Validation: one target per priority per agreement |
| Site | Site | ID\_Account = ID\_Account; IsBillingAddress = IsBillingAddress; ID ≠ ID | Validation: one billing address per account |

The Agreement match ignores status, so the approval script must also skip Draft agreements and those cancelled before the work date. AgreementCoverage is looked up in that script by agreement and service.

Ticket Detail reads four more plain buoys, each matching a foreign key to ID, for display only:
- TKT\_Agreement\_Plan shows the agreement's plan name.
- TKT\_TimeEntry\_Staff and TKT\_TimeEntry\_CatalogItem show the names on locked time rows.
- TKT\_Charge\_CatalogItem shows the item on locked charge rows.

Cascade delete applies to three pairs only: Plan to PlanCoverage, Plan to SLATarget, and Invoice to InvoiceLine. No privilege set can delete an invoice; only the `Invoice - Delete Draft` script does, and only a Draft. Everything else is retired through a status or IsActive.

## Business rules

Coverage is decided when time is approved, and overage is calculated once, when the month closes.

### Coverage at approval

| CoverageResult | When | Rate | Uses included hours |
| --- | --- | --- | --- |
| Covered | Service is fully included | 0 | No |
| Hours | Service draws on the monthly allowance | 0; overage is billed on the period | Yes |
| Discounted | Service has a plan discount | UnitPrice × (1 - DiscountPct) | No |
| Excluded | Service is excluded or has no coverage row | UnitPrice | No |
| No agreement | No active agreement on WorkDate | UnitPrice | No |

Time approved after its month has closed goes to the next open period and keeps its original WorkDate.

### Month-end billing

1. Stop if the month has Draft or Submitted time for the account.
2. Total the Hours entries. Overage is Max ( 0 ; hours used - IncludedHours ).
3. Create a draft invoice with the plan fee, the overage, each billable time entry and each approved charge.
4. Mark the sources Billed and close the period.
5. After review, post the invoice, assign its number and store the PDF.

Steps 2 to 4 run for one account inside Open Transaction and Commit Transaction. A failure leaves nothing half-billed. Deleting a draft or voiding an invoice must return its time and charges to Approved and reopen the period.

Test case: a $900 plan with 10 included hours and a $140 overage rate. The client uses 12.5 hours, plus 2 hours of a $150 service at 10% off.

| Line | Calculation | Amount |
| --- | --- | --- |
| Plan fee |  | $900.00 |
| Overage | 2.5 × $140 | $350.00 |
| Discounted service | 2 × $135 | $270.00 |
| Subtotal before tax |  | $1,520.00 |

### SLA clock

- Due times are set when the ticket opens and recalculated if Priority changes.
- Business clocks skip closed hours, non-work days and holidays. 24x7 clocks run continuously.
- Waiting on client pauses the resolution clock. Resuming extends ResolutionDueAt by the paused time.
- Overdue lists find on the stored due fields against the current timestamp, which avoids an unstored calculation.
- The custom functions `SLA_State` and `SLA_StepsUsed` give every deadline display its state (none, met, missed, paused, overdue, soon or track) and its ten-step meter. They measure wall-clock time, so the meter is approximate for business-hours agreements. The stored due times stay exact.

### Ticket status

A calculated value list offers only the allowed next steps. TicketStatusNext holds them, and the TicketStatusNext value list reads it through the self-join TKT\_Ticket\_Self. Users pick from a pop-up on TicketStatusNew\_g, and Ticket - Change Status makes the change and writes StatusHistory.

| Current status | Can move to |
| --- | --- |
| New | Assigned |
| Assigned | In progress |
| In progress | Waiting on client, Resolved |
| Waiting on client | In progress, Resolved |
| Resolved | Closed, In progress |
| Closed | None; open a new ticket |

### Locks

| Record | Locks when | Exception |
| --- | --- | --- |
| Agreement terms | Status leaves Draft | Activation, renewal and cancellation scripts |
| TimeEntry | Status is Approved or Billed | Return script (Approved), void script (Billed) |
| Charge | Status is Billed | Void script |
| Invoice and lines | Always: every role sees them view-only | Month-end, post, PDF, payment, void and delete-draft scripts |

The layout uses conditional field editability. Record-level privileges enforce the same condition, so an import or a different layout cannot bypass it. The scripts named above run with full access.

### Field annotations for AI

| Field | Annotation |
| --- | --- |
| Ticket::ResolutionDueAt | Deadline to resolve. A ticket is overdue when this is in the past and ResolvedAt is empty. |
| Ticket::ResolutionMet | 1 = resolved on time, 0 = resolved late, empty = not resolved yet. |
| TimeEntry::BilledMinutes | Rounded minutes used for billing. Use Minutes for actual time worked. |
| AgreementPeriod::OverageHours | Hours beyond the monthly allowance. Empty until the period is closed. |
| Agreement::EffectiveEndDate | Use for date comparisons. The year 3999 means open-ended. |

## Build order

1. Staff, Setting, Holiday, privilege sets and the Clients tables
2. Catalog, plans and the agreement activation script
3. Tickets, notes, status rules and the SLA clock
4. Time entry and approval, with the coverage rules
5. Month-end billing, invoice PDF, payments and voids
6. AI triage, similar tickets and reply drafts

## Version 1 limits

- An account has one agreement at a time.
- Unused hours expire at month end.
- Agreements run in whole calendar months, with no proration.
- The plan fee is billed at the end of the month it covers.
- One tax rate applies per account, in one currency.
