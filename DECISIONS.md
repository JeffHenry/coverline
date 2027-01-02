# Decisions

## 2026-12-29 — Phase 0: test the kit

**Built** (in Coverline_SCRATCH.fmp12 only; Coverline.fmp12 untouched): tables
TestAgreement and TestTimeEntry with UUID keys, foreign keys, the five standard
fields and one stored calculation each; occurrences AGR_TestTimeEntry and
TIM_TestAgreement; a one-predicate relationship and a three-predicate
(`=`, `≥`, `≤`) relationship; value lists TestAgreementStatus (custom) and
TestAgreementStatusNext (calculated); layouts zz_TestAgreement, zz_TestTimeEntry
and Test Agreement Detail (with a portal); scripts "Test - Create Agreement With
Time" and "Test - Get Next Statuses" in a Test folder; privilege set Test
Technician; an AI annotation on TestAgreement::EffectiveEndDate. One `filemaker`
batch, dry-run first, 35/35 ops committed, every item read back from a fresh
process.

**Developer decisions**

- SCHEMA.md and BUILD_BRIEF.md conventions win over the universal ADK baseline.
  Recorded as project standards in `.adk/standards/naming.md` (standard fields
  `ID`/`CreatedAt`/`CreatedBy`/`ModifiedAt`/`ModifiedBy`, `_c`/`_g` suffixes,
  `ID_<Table>[_Role]` keys, anchor-buoy occurrence names, `Module - Action`
  scripts without parameters in the name, `zz_` utility layouts).
- Script results are `{"error", "message", "data"}`, recorded in
  `.adk/standards/patterns.md`.
- Set Error Capture is on only around a step whose error is checked next, per
  BUILD_BRIEF, not at the top of every script as the baseline header has it.
  Recorded by replacing the "Script commenting headers" section in
  `.adk/standards/patterns.md`.
- A separate scratch file, Coverline_SCRATCH, is connected in adk.json for kit
  tests. It has no account password.

**Findings that shape later phases**

- The kit created and read back every Phase 0 item; nothing needed a manual
  workaround to exist. Only runtime enforcement of the privilege set needs a
  person, because it needs a test account with a password. The developer ran
  that test on a Test Technician account: it passed (a Draft agreement is
  editable, an Active one is refused).
- Auto-enter `Get ( UUID )` fires at New Record even inside Open Transaction, so a
  parent's ID is available to its child records before the commit.
- A script's Set Field writes into an ID field set to "prohibit modification".
  That option stops users, not scripts; field-level privileges are what stop a
  script that does not run with full access.
- After Revert Transaction with a custom error, `Get ( LastError )` read right
  after Commit Transaction returns that code (5001 in the test). Phase 5 can rely
  on this to report why a month-end run rolled back.
- A calculated value list must name fields as `Occurrence::Field`, and it
  evaluates against the current record. This is how Phase 3 will build the
  ticket next-status list.
- A new privilege set gets the `fmapp` and `fmreauthenticate10` extended
  privileges by default; Phase 1 must set extended privileges explicitly.
- Record counts can be checked with `filemaker` `evaluate:calculation` running
  ExecuteSQL, without installing ADK's web viewer components in the file.

**Saved:** `xml/Coverline_SCRATCH.xml` (Save a Copy as XML after Phase 0).

## 2026-12-29 — Phase 1: foundation and clients (#5)

**Built** (in Coverline.fmp12): tables Staff, Setting, Holiday, Account, Site,
Contact, Asset and Configuration, each with the five standard fields; anchor
Account with buoys ACC\_Site, ACC\_Contact, ACC\_Asset, ACC\_Staff\_Manager,
ACC\_Contact\_Billing, ACC\_Contact\_Site and ACC\_Asset\_Site; filter occurrence
CFG\_Staff\_Active; value lists AccountStatus, AssetType, AssetStatus, StaffRole,
StaffActive, ContactByAccount and SiteByAccount; layouts Account List, Account
Detail (Sites, Contacts and Assets portals on a tab control) and one hidden
`zz_` layout per table; scripts `Setup - Generate Sample Data`,
`Setup - Generate Sample Data UI` and `Startup - Open File`; privilege sets
Technician, Dispatcher, Billing and Manager. FileMaker's default Coverline
table, occurrence and layout were deleted. The file opens on Account List, runs
`Startup - Open File` on OnFirstWindowOpen, and has no automatic login. Every
batch was dry-run first and read back from a fresh process.

**Developer decisions**

- Role matrix, as in issue #5:
  - **Technician:** views client data; edits assets and a contact's Email, Phone
    and JobTitle, and a site's AccessNotes; no access to Setting.
  - **Dispatcher:** creates and edits accounts, sites, contacts and assets; the
    commercial fields (TaxRate, PaymentTermsDays, ID\_Contact\_Billing,
    AccountStatus) and ID\_Staff\_Manager are view-only.
  - **Billing:** owns the commercial fields; ID\_Staff\_Manager and assets are
    view-only.
  - **Manager:** creates and edits everything, including Staff, Setting and
    Holiday.
  - The five standard fields and Setting::NextInvoiceNumber are view-only in
    every set. Layouts are view-only with modifiable records, scripts are
    executable only, value lists are view-only, and extended privileges are set
    explicitly to `fmapp` and `fmreauthenticate10`. Only Billing and Manager may
    export.
- No role deletes records, except that the Manager may delete holidays dated
  after today. Accounts and the rest are retired through a status or IsActive
  (an account is closed with AccountStatus "Closed"), so history stays attached.
- AccountStatus auto-enters "Prospect", so an account a Dispatcher creates has a
  status even though the Dispatcher cannot edit it.
- The active-staff pop-up uses the developer's filter technique: a global
  `Configuration::True_g` equal to 1, related to `CFG_Staff_Active::IsActive`,
  with StaffActive taking related values starting from Configuration. It replaced
  a helper field on Staff (`ActiveID`), which was deleted. The table is named
  Configuration rather than Global because GLOBAL is a reserved word in SQL.
  Configuration has the code `CFG` in `.adk/standards/naming.md`.
- `Startup - Open File` sets `True_g` to 1. It runs with full access, so the
  roles' view-only field access cannot block it.
- A script that shows dialogs around a dialog-free logic script takes the logic
  script's name plus ` UI`, and the logic script is hidden. Recorded in
  `.adk/standards/naming.md`. The roles have no access to either Setup script.
- The sample-data generator is deterministic. It uses fixed fictional name pools
  picked by index, so A-1001 to A-1008 are the same on every run. It refuses
  with 5100 outside `[Full Access]`, 5102 for impossible counts, and 5101 when
  data exists and `replace` is not true. With `replace`, it deletes Staff,
  Account, Site, Contact and Asset in its own transaction, then generates
  everything in a second one. It never deletes the Setting or Configuration
  record; it creates each only if missing. After a successful commit it resets
  the AccountNumber serial to follow the last account generated.
- Boolean fields show as plain number fields on the Phase 1 layouts. Checkboxes
  wait until the interfaces are built.

**Findings that shape later phases**

- **Menu commands "Editing only"** takes away New Record and Delete Record, even
  where record privileges allow them. All four sets now use "All", and record
  and field privileges do the enforcing.
- **A two-field value list** lists a record whose first field is empty when its
  second field has a value. Filtering by emptying the ID field (`ActiveID`) does
  not hide inactive staff.
- **A related value list that starts from an unrelated occurrence** worked only
  with a global on the left of the relationship. A stored field there (`IsTrue`,
  a stored calculation of 1) gave no values, even with the Configuration record
  in place and visited first.
- **A hosted global starts every session with the value saved when the file was
  last closed locally.** A calculation with global storage that references no
  field is never recalculated, so it stayed empty. Any global the file relies on
  has to be set by `Startup - Open File`, which on FileMaker Server is the only
  dependable way.
- **Renaming a table** also renames a table occurrence of the same name.
- **A script's `filemaker` read token** goes stale when the same run renames
  objects the script refers to. Rename in one run, then re-read and patch.
- **Deleting a field** leaves its field object and label on any layout where
  FileMaker placed it, such as `zz_` layouts made after the field.
- **In a dry run**, layouts created earlier in the same batch are
  `layout_not_found` to script steps. Apply the layouts first, then dry-run the
  scripts.
- **Edge case:** an account whose manager later becomes inactive shows the
  manager's raw ID in the StaffActive pop-up. Account Detail also shows the
  related name ("Manager on record") for that reason.

**Tests** (expected and actual matched unless noted)

- Generator default run: error 0, with 6 staff, 8 accounts, 12 sites, 25
  contacts, 40 assets and 1 Setting record.
- Every account has exactly one billing site, and its billing contact can
  approve charges. Managers alternate between Rosa Alvarez and Dev Patel.
- No contact or asset sits on another account's site.
- A second run without `replace` returned 5101 and changed nothing.
- A run with `replace` gave identical data (same checksum), and the next
  account number was A-1009.
- A fresh session's join on `True_g = IsActive` lists the five active staff,
  without Sam Brooks.
- Developer, in FileMaker Pro: the role tests per account (Technician, Dispatcher,
  Billing and Manager), the manager pop-up as ralvarez, New and Delete Record
  availability, the future/past holiday delete, the UI script's dialogs, and the
  Setup scripts being unavailable to the roles.

**Saved:** `xml/Coverline.xml` (Save a Copy as XML after Phase 1).

## 2026-12-30 — Phase 2: catalog, plans and agreements (#7)

**Built** (in Coverline.fmp12): tables CatalogItem, Plan, PlanCoverage,
SLATarget, Agreement, AgreementCoverage, AgreementSLA and AgreementPeriod, each
with the five standard fields. Plan anchor `PLN` with PLN\_PlanCoverage,
PLN\_PlanCoverage\_CatalogItem and PLN\_SLATarget; Agreement anchor `AGR` with
AGR\_Plan, AGR\_Plan\_PlanCoverage, AGR\_Plan\_SLATarget, AGR\_Account,
AGR\_Agreement\_Prior, AGR\_Agreement\_Renewal, AGR\_AgreementCoverage,
AGR\_AgreementCoverage\_CatalogItem, AGR\_AgreementSLA and AGR\_AgreementPeriod;
ACC\_Agreement on Account; filter occurrences CFG\_Plan\_Active and
CFG\_CatalogItem\_Active; five validation self-joins (`<Table>_Duplicate<What>`).
Value lists ItemType, UnitOfMeasure, CoverageType, Priority, ClockType,
AgreementStatus, PlanActive and CatalogItemActive. Layouts Plan Detail, Agreement
List and Agreement Detail, an Agreements tab on Account Detail, and one hidden
`zz_` layout per new table. Scripts `Agreement - Activate`, `Agreement - Renew`
and `Agreement - Cancel` (hidden, full access, dialog-free) with their ` UI`
button scripts. Custom functions `SQL_TableName` and `SQL_FieldName`. The
sample-data generator now also builds the catalog, plans and agreements.
Privileges for the four roles. Every batch was dry-run first and read back from
a fresh process.

**Developer decisions**

- **Price:** MonthlyFee, IncludedHours and OverageRate are lookups from the plan,
  copied when the plan is chosen. They stay editable in Draft, and activation
  keeps them. Changing the plan afterwards changes no agreement.
- **First period:** activation creates one period, for the later of the
  StartDate month and the current month. Backdated months are not created.
  Later months are created at month-end close (Phase 5).
- **Cancel:** status becomes Cancelled and EndDate becomes the last day of the
  current month, or of the first month when the agreement has not started yet.
  An earlier EndDate is kept. A Draft can be cancelled and keeps its EndDate.
- **Renew:** creates a Draft linked by ID\_Agreement\_Prior, on the same plan,
  priced from the plan's current values. It starts the day after the prior
  EndDate and runs the same number of months. The prior agreement stays Active
  until its EndDate, and the renewal is activated normally. A cancelled renewal
  does not block a new one.
- **Overlap:** an agreement occupies its account from StartDate to
  EffectiveEndDate when it is Active or Expired, or Cancelled with at least one
  period. A Draft, or a Draft that was cancelled, occupies nothing.
- **Expired** is not set by anything yet. Month-end close sets it (Phase 5).
- **Locks:** Billing and Manager edit an agreement only while it is Draft. The
  status, the number and EffectiveEndDate are view-only to every role; only the
  scripts change them. The coverage, SLA and period rows are view-only.
- **Roles:** Technician and Dispatcher view the catalog, plans and agreements,
  cannot see CatalogItem::UnitCost and cannot run the Agreement scripts. Billing
  and Manager create and edit catalog items and plans; only the Manager deletes
  plan coverage and SLA rows.
- **Relationships before SQL.** A rule the graph can express uses a
  relationship: the uniqueness validations, the plan rows Activate copies and
  the renewal check. ExecuteSQL is kept where the graph cannot express the rule
  without a new field (the overlap check) or there is no record context (the
  generator's whole-table counts). Every name in a query comes from
  `SQL_TableName ( field )` or `SQL_FieldName ( field )`, so a rename follows
  through, and the names are quoted. Recorded in `.adk/standards/patterns.md`
  ("ExecuteSQL") and `naming.md`.
- **Validation self-joins** hang off the base-named occurrence and are named
  `<Table>_Duplicate<What>`. Phase 1's one-billing-address rule on
  Site::IsBillingAddress moved from SQL to `Site_DuplicateBillingAddress`.
- **Custom validation messages** on every rule a user can trigger, worded for
  the user rather than naming the field.
- **Dialogs:** button 1 is the safe choice (Cancel, Keep agreement) and is the
  Enter key; the action is button 2. Esc does nothing in a custom dialog, so it
  is not relied on. This settles the Phase 1 question; no buttons were swapped.
- **Deviation from the plan:** the Account to ACC\_Agreement relationship allows
  creating related records, so a Draft is created from the account's
  Agreements portal. That is the only place that sets ID\_Account. Each portal
  row and Agreement List row has an Open button to Agreement Detail.
- HoursUsed\_c and HoursRemaining\_c on AgreementPeriod wait for TimeEntry
  (Phase 4). AgreementPeriod::ID\_Invoice is a plain field until Invoice exists
  (Phase 5).

**Findings that shape later phases**

- **`Enter Find Mode` written without options gets Pause on**, FileMaker's
  default. In a logic script working in an off-screen window, the script waited
  for a Continue nobody could see, and FileMaker Pro hung at 0% CPU until it was
  ended. Fixed by setting Pause off. Write every option of a step explicitly,
  and read back every key FileMaker stores, not only the keys sent.
- **A field's validation calculation must name its own field as `Self`** when
  the field is created; naming the field is refused as missing.
- **A lookup and an auto-enter calculation on one field:** the calculation
  replaced the lookup. MonthlyFee and OverageRate are lookups only, with a
  validation that they have at most two decimals.
- **Logic scripts work in their own window** (New Window on a `zz_` layout, off
  screen) so the user's found set is untouched, and close it before Exit Script.
- **FileMaker SQL** accepts `IN ( SELECT … )` subqueries and quoted names with
  aliases. A failed query returns `"?"`, which compares as not equal to 0.
- **A privilege set's script grant equal to its default is not stored**, so it
  reads back as absent.
- **`update:field` with only `validation.message`** reports OK but the message
  is not stored. Send the message together with the field's validation rules.
- **A field with no validation rule cannot hold a message.**
  AgreementCoverage::DiscountPct has none, because Activate copies it.
- **`adk script run` waits 60 seconds.** A script still running then is not
  stopped. Check the data before running anything else, because a second run
  queues behind the first.
- **Script results give dates in the file's format** (`1/31/2027`), which
  `GetAsDate` reads back in this single-locale file.

**Tests** (expected and actual matched unless noted)

- Generator default run: error 0, with 10 catalog items, 3 plans, 18 plan
  coverage rows, 12 SLA targets, 7 agreements (5 Active, 1 Draft, 1 Cancelled)
  and 6 periods. Closed account A-1007 has no agreement.
- Activation copied each plan's 6 coverage and 4 SLA rows: 36 of 36 coverage
  rows, 24 of 24 SLA rows and 8 of 8 discounts match their plan. Periods are
  December 2026 for agreements already started and January 2027 for those
  starting then, each with the agreement's fee, terms and account.
- Changing Standard's MonthlyFee to 950 left AG-1001 and its period at 900
  (developer).
- A Draft overlapping AG-1001 was refused with 5205 (developer). A renewal
  starting the day after its prior agreement ends activated.
- Renew AG-1004 created a linked Draft from 2027-01-01 to 2027-12-31 at the
  plan's price. A second renewal returned 5213, a Draft 5211, an open-ended
  agreement 5212. After the renewal was cancelled, a new one was created and
  activated.
- Cancel: an agreement started in December ended 2026-12-31, one starting in
  January ended 2027-01-31, a Draft kept its EndDate, and an already cancelled
  agreement returned 5221. Activate on an Active agreement returned 5201.
- A duplicate plan coverage row and a second billing address were refused with
  the custom messages (developer).
- As Billing, an Active agreement's terms could not be edited and a Draft's
  could; Technician and Dispatcher could not run Activate (developer).
- A second generator run without `replace` returned 5101. Runs with `replace`
  gave identical data across catalog, plans, coverage, SLA, agreements, periods
  and accounts, before and after the SQL changes.

**Saved:** `xml/Coverline.xml` (Save a Copy as XML after Phase 2).

## 2026-12-30 — Phase 3: tickets and SLA clock (#9)

**Built** (in Coverline.fmp12): tables Ticket, TicketNote and StatusHistory, each
with the five standard fields. Ticket anchor `Ticket` with TKT\_Account,
TKT\_Contact, TKT\_Site, TKT\_Asset, TKT\_Agreement, TKT\_AgreementSLA (ID\_Agreement
and Priority), TKT\_Staff\_Assigned, TKT\_TicketNote with TKT\_TicketNote\_Staff and
TKT\_TicketNote\_Contact, TKT\_StatusHistory with TKT\_StatusHistory\_Staff,
TKT\_Contact\_OfAccount, TKT\_Site\_OfAccount, TKT\_Asset\_OfAccount and the self-join
TKT\_Ticket\_Self; ACC\_Ticket on Account. Value lists TicketCategory, TicketSource,
TicketStatus, NoteType, TicketStatusNext, AccountAll, ContactByTicket, SiteByTicket
and AssetByTicket. Layouts Ticket List, Ticket Detail (Notes and Timeline tabs), a
Tickets tab on Account Detail, and zz\_Ticket, zz\_TicketNote and zz\_StatusHistory.
Scripts `SLA - Get Calendar`, `SLA - Calculate Due At`, `SLA - Count Clock Minutes`,
`Ticket - Set Due Times`, `Ticket - Open`, `Ticket - Change Status` and
`Ticket - Add Note` (hidden, full access, dialog-free), with `Ticket - Open UI`
(OnRecordCommit), `Ticket - Set Due Times UI` (OnObjectSave on Priority),
`Ticket - Change Status UI` (OnObjectModify on the status pop-up),
`Ticket - Add Note UI` and `Ticket - New UI`. Privileges for the four roles. The
sample-data generator now builds 20 tickets and walks them through their statuses
with the ticket scripts. Every batch was dry-run first and read back from a fresh
process.

**Developer decisions**

- **Status changes are script-only.** TicketStatus is view-only in every role. The
  stored calculation `TicketStatusNext` (the allowed next steps) feeds the value
  list `TicketStatusNext` through `TKT_Ticket_Self`. A pop-up on the global
  `TicketStatusNew_g` runs `Ticket - Change Status UI`. Both fields were added to
  SCHEMA.md. A stored calculation can be indexed, which a value list needs, and an
  import or another layout cannot get around the transition rules or the history.
- **First response** is the first staff note of type "Client reply". Notes are added
  only through `Ticket - Add Note`, which sets FirstResponseAt in the same
  transaction.
- **Reopening** (Resolved to In progress) credits the time the ticket spent in
  Resolved as paused, the same as Waiting on client, and clears ResolvedAt. A ticket
  reopened days later is not overdue at once.
- **Generator:** adds tickets, and the Setup UI dialog now shows every count (the
  follow-up left from Phase 2).

**Design notes**

- **One formula for the resolution clock.** ResolutionDueAt = SLA ( OpenedAt ;
  ResolutionMinutes + PausedMinutes ), where PausedMinutes counts clock minutes:
  business minutes on a Business clock, elapsed minutes on a 24x7 clock. Resuming
  and a priority change recalculate it the same way.
- **The agreement in force** on the day a ticket opens follows Phase 2's occupancy
  rule: Active or Expired, or Cancelled with at least one period, with the day
  between StartDate and EffectiveEndDate. A Draft gives no SLA. ID\_Agreement stays
  fixed when the priority changes.
- **Opening runs inside the user's commit.** `Ticket - Open` works on the
  uncommitted record and writes the first StatusHistory row through
  TKT\_StatusHistory, which allows creation, so the ticket and its first row are
  saved together. A later history row is created on zz\_StatusHistory inside
  `Ticket - Change Status`'s transaction.
- **Trigger scripts return True or False.** A JSON result reads as False and would
  cancel the commit. Recorded in `.adk/standards/naming.md`.
- **The business calendar** (hours, work days, holidays) is read once per
  calculation by ExecuteSQL, because SLA scripts have no record context and
  Technicians cannot see Setting. The SLA scripts run with full access.
- **Rounding:** clock minutes are whole minutes rounded down, and due times are
  rounded to the second. Unrounded, a resume left floating-point noise such as
  10:33:04.999999.
- **`at` and `staffId` parameters** on Change Status and Add Note let the generator
  and future imports record past times and authors. The UI never sends them.
  `Ticket - Open` records no staff member when the account has no Staff record,
  as with fmADK.

**Deviations from the plan**

- **Priority auto-enters "Normal".** Priority is required and view-only to
  Technicians, so without it a Technician could not save a new ticket. A Dispatcher
  sets the real priority, which recalculates the due times.
- **Ticket - Change Status and Ticket - Add Note take `staffId`.** The generator
  runs under an account with no Staff record, so the notes it writes needed an
  author.
- **Object triggers** can't be set in `create:layout`. They were added with
  `update:layout` `updateObjects` once the objects existed.

**Findings that shape later phases**

- **Create a layout in one run and refer to it in the next.** A layout that a button,
  a script step or another layout refers to must exist before the run, not earlier
  in the same batch, even on a real run. A script created earlier in the batch can
  be referred to.
- **Script `body` steps need a numeric `stepID`.** A step name alone is refused.
  `filemaker help script steps` lists the IDs.
- **FileMaker stores function names in its own casing** (`GetAsTimeStamp`,
  `CurrentTimeStamp`). A read-back difference that is only casing shows the
  calculation was parsed.
- **Show Custom Dialog input fields can target `$variables`**, so a dialog needs no
  global field.
- **A button's Perform Script is stored with `onError: "pause"`**, FileMaker's
  default.
- **The Data API tool** needs ADK's web viewer components in the file, so the
  holiday test used a temporary hidden script instead. It added the holiday, ran
  the case and deleted the holiday in one run, and the script was then deleted.

**Tests** (business hours 8:00 to 17:00, Monday to Friday)

| Case | Expected | Actual |
| --- | --- | --- |
| Opened Fri 2027-01-08 16:30, 60 business min to respond | Mon 8:30 | Mon 1/11 8:30 |
| Same start, 240 business min to resolve | Mon 11:30 | Mon 1/11 11:30 |
| First case, Mon 2027-01-11 a holiday | Tue 8:30 | Tue 1/12 8:30 |
| Opened Sat 10:00, 60 min, 24x7 clock | Sat 11:00 | Sat 1/9 11:00 |
| New ticket moved straight to Resolved | Refused | 5321 "Allowed: Assigned." |
| Account with no agreement | Saved, due times empty | T-1018 (A-1007), T-1008/9 (Draft only), T-1019/20 (starts next month): saved, ID\_Agreement and due times empty |

Also checked:

- **Pause credit:** T-1005 resumed at 2026-12-30 10:00 after Waiting on client
  since 12/22 21:00. It credited 2280 business minutes (12/25 and the weekend
  skipped), and ResolutionDueAt moved from 12/29 17:00 to 1/6/2027 10:00. Both
  match a hand calculation.
- **Sample due times:** all 20 sample tickets' due times were checked by hand. The
  checks covered Christmas, New Year's Eve, the weekend, 24x7 clocks, a ticket
  opened on a holiday, and a reopen whose pause fell outside business hours
  (0 minutes credited).
- **Generator:** a run with `replace` gave 20 tickets, 15 notes and 67 history
  rows (20 openings plus 47 changes), with every earlier count unchanged.

**Developer checks in FileMaker Pro, and the changes they led to**

- **Technician:** a new ticket saved with its "Opened" timeline row. Notes worked.
  Billing's restrictions held.
- **Technicians cannot assign or set Priority**, which is the approved matrix. As a
  result a Technician could not move a new ticket out of New, because Assigned needs an
  assignee. Decision: add a **Take ticket** button. `Ticket - Take` (hidden, full
  access) finds the current user's active Staff record (5342 if there is none) and
  runs `Ticket - Change Status` with the new `assignTo` parameter. That sets
  ID\_Staff\_Assigned and moves the ticket to Assigned in one transaction, with the
  note "Taken by <name>". `Ticket - Take UI` saves the ticket first. The button
  shows only on a saved New ticket. ID\_Staff\_Assigned and Priority stay view-only
  to Technicians, so Dispatchers still triage and reassign. Billing cannot run
  either script.
- **The status pop-up showed "<No Values>" on a new ticket.** A self-join finds no
  record until the ticket is first saved, and a Closed ticket has no next step. The
  developer asked for a click that checks before the field is entered, and a
  grayed-out look. Made as: conditional formatting that grays the pop-up when
  `TKT_Ticket_Self::TicketStatusNext` is empty, and a transparent button over it,
  hidden whenever a move is allowed. The button runs `Ticket - Change Status UI`,
  which now explains first: "Save the ticket first" or "A closed ticket can't
  change". OnObjectEnter could not do this, because it runs after the field is
  entered and cannot cancel. A field defined as a button would have needed two
  clicks to open the list.
- **Tested here:** `Ticket - Take` as fmADK, which has no Staff record, returned
  5342. `Ticket - Change Status` with `assignTo` moved T-1004 from New to Assigned,
  with the assignee and the history note in one commit. The sample data was then
  regenerated.
- **Finding:** only the normal state of the transparent button's local style was
  stored. The hover and pressed states sent with it are not in the read-back.
- **Retested in FileMaker Pro as a Technician:** passed. The pop-up is gray, with
  the right message, before the first save and on a Closed ticket. Take assigns
  the ticket and moves it to Assigned. The overlay shows no hover highlight.

**Saved:** `xml/Coverline.xml` (Save a Copy as XML after the Phase 3 retest).

## 2026-12-30 — Phase 4: time and coverage (#11)

**Built** (in Coverline.fmp12):
- Table TimeEntry, with the five standard fields.
- AgreementPeriod gets HoursUsed\_c and HoursRemaining\_c.
- Time anchor `TimeEntry` with TIM\_Ticket, TIM\_Account, TIM\_Staff, TIM\_Staff\_Approver, TIM\_CatalogItem, TIM\_Agreement\_OnDate and TIM\_AgreementPeriod\_OnDate. The two OnDate occurrences match on ID\_Account plus the work date between the start and end dates.
- TKT\_TimeEntry on Ticket allows creation and sorts by WorkDate. AGR\_AgreementPeriod\_TimeEntry hangs off the period portal's occurrence.
- Value lists EntryStatus and CoverageResult.
- Hidden, full-access, dialog-free scripts `Time - Submit Entry`, `Time - Approve Entry` and `Time - Return Entry`, with button scripts `Time - Submit Entry UI`, `Time - Approve Entry UI`, `Time - Approve Found Set UI` and `Time - Return Entry UI`.
- Layouts Time List and zz\_TimeEntry, a Time tab on Ticket Detail, and Hours used and Hours left columns on Agreement Detail's periods.
- Privileges for the four roles.
- The sample-data generator now adds 17 time entries and walks them through the Time scripts.

Every batch was dry-run first and read back from a fresh process.

**Developer decisions**

- **Lock at Approved.** Coverage, rate and amount are decided once, at approval, so an edited Minutes would leave them stale. Every role's record privileges allow editing only while an entry is Draft or Submitted. `Time - Return Entry` sends a Submitted or Approved entry back to Draft and clears the approval fields. SCHEMA.md's Locks row now reads "Approved or Billed".
- **The period an entry counts against** is the agreement's earliest Open period that ends on or after WorkDate. That is the WorkDate month when it is open. Otherwise it is the next open one, which covers SCHEMA's "closed month goes to the next open period" rule and work dated before the first period. If no Open period exists yet (for example, January work approved before December closes), approval is refused with 5404.
- **Generator** extended in this phase, so Phase 5's month-end has time data to bill.

**Design notes**

- **The agreement in force** on WorkDate follows the Phase 2 rule `Ticket - Open` uses: Active or Expired, or Cancelled with at least one period. The coverage row is then read by agreement and service, as SCHEMA asks. A Draft, or an agreement that starts later, gives No agreement.
- **HoursUsed\_c uses ExecuteSQL**, not a Sum over AGR\_AgreementPeriod\_TimeEntry. Every approved entry with an agreement carries ID\_AgreementPeriod, including Discounted and Excluded ones, because Phase 5 bills them on the period's invoice. The relationship can't filter on CoverageResult = Hours without a constant field that SCHEMA doesn't have. It sums BilledMinutes / 60 for Approved and Billed Hours entries.
- **The allowance draws BilledMinutes**, the rounded time, not Minutes. 50 minutes uses a full hour of a Hours plan.
- **The rate is rounded to cents, then multiplied by billed hours:** `Round ( UnitPrice × ( 1 − DiscountPct ) ; 2 )`, then `Round ( Rate × BilledMinutes / 60 ; 2 )`.
- **A service must be hourly.** ID\_CatalogItem is validated against `TIM_CatalogItem::UnitOfMeasure = "Hour"`, and the pop-up reuses CatalogItemActive. A dedicated hourly-service list would need a constant field.
- **Defaults:** ID\_Staff auto-enters the current user's Staff record through TIM\_Staff. ID\_Account follows the ticket as an auto-enter calculation that overwrites. Minutes is calculated from StartTime and EndTime when both are filled.
- **Roles:**
  - Technician and Dispatcher create time, and edit or delete only their own Draft entries.
  - Billing and Manager edit Draft and Submitted entries, approve and return.
  - The approval scripts are not accessible to Technician and Dispatcher. The Approve and Return buttons are also hidden outside Billing, Manager and [Full Access].
  - Approval fields, EntryStatus and ID\_Account are view-only to everyone.
- **Every status change writes StatusHistory** (SourceTable "TimeEntry"). The approval note records the result, for example "Discounted at 135, 120 billed minutes".

**Findings that shape later phases**

- **A field definition can only use occurrences related to its context.** `SQL_FieldName ( Staff::ID )` in a TimeEntry auto-enter failed with 103. Use a related occurrence, or give the calculation another occurrence of the same table as its context.
- **Windows PowerShell 5.1 strips the double quotes from JSON passed to `adk script run --parameter`.** Escape them (`'{\"replace\":true}'`).

**Tests** (15-minute increment, SVC-ONSITE at $150, work dated 12/15/2026)

| Case | Expected | Actual |
| --- | --- | --- |
| 50 minutes entered (AG-1002) | BilledMinutes = 60 | 60 |
| Service marked Covered, 60 minutes (AG-1006's row set to Covered) | Amount 0, allowance unchanged | Covered, 0; AG-1006 10 of 10 hours left |
| Service marked Hours, 60 minutes (AG-1001) | Amount 0, allowance down 1 hour | Hours, 0; AG-1001 10 → 9 hours left |
| Service discounted 10%, 120 minutes (AG-1002) | Rate $135, Amount $270 | 135, 270 |
| Service with no coverage row, 60 minutes (AG-1004's row deleted) | Excluded, Amount $150 | Excluded, 150 |
| Account with no agreement, 60 minutes (A-1007) | No agreement, Amount $150 | No agreement, 150 |

Also checked:
- Approving an Approved entry is refused with 5401.
- Returning the Hours entry cleared all seven approval fields and put AG-1001 back to 10 hours left.
- January 2027 work on AG-1001, which has no January period yet, was refused with 5404 and stayed Submitted.
- Every approval wrote Draft → Submitted → Approved history.
- The test scripts were deleted. A generator run with `replace` restored the coverage rows (36) and gave 17 time entries: 12 Approved, 3 Submitted and 2 Draft.
- Each approved entry matches a hand calculation. AG-1001 used 3.25 of 10 hours (60 + 90 + 45 billed minutes), and the $175 security service over 75 minutes came to $218.75.

**Developer checks in FileMaker Pro**

- **Time List was too wide.** It was 1,675 points on a 1,024-point layout, so the Approve, Return and Approve all buttons sat off screen for Billing. Each row is now two lines: who and what on the first, summary and billing on the second, with Submit and Approve at the end of line 1 and Return under Approve. Header 60, body 64, rightmost edge 990. Read back with no mismatches and every hide condition kept.
- **Retested as a Technician and as Billing:** passed. The technician logged and submitted time on a ticket's Time tab. Billing saw and used Approve, Approve all shown and Return on Time List.
- **Left for later:** the Phase 3 Take ticket button on Ticket Detail runs to 1,070 points, so about 46 points are cut off. Moving it to left 822, top 136, under the other three buttons, fixes it.

**Saved:** `xml/Coverline.xml` (Save a Copy as XML after the Phase 4 retest).

## 2027-01-01 — Phase 5: month-end billing, invoice PDF, payments and voids (#13)

**Built** (in Coverline.fmp12):
- Tables Charge, Invoice, InvoiceLine and Payment, each with the five standard fields. AgreementPeriod::ID\_Invoice is now indexed.
- Occurrences for the new anchors: `INV_*` (Account, billing contact, Site, InvoiceLine, Payment, AgreementPeriod), `INL_*` (Invoice, Invoice's Account, Setting), `CHG_*` (Account, Ticket, CatalogItem), and `ACC_Charge`, `ACC_Invoice`, `TKT_Charge`.
- Value lists ChargeStatus, InvoiceStatus, LineType and PaymentMethod.
- Hidden, full-access, dialog-free scripts:
  - `Billing - Bill Account` and `Billing - Run Month End`.
  - `Invoice - Release Sources`, `Invoice - Post`, `Invoice - Save PDF`, `Invoice - Delete Draft` and `Invoice - Void`.
  - `Payment - Record` and `Charge - Approve`.
  Each has a matching `UI` script for its button. `Invoice - Post UI` posts and then saves the PDF.
- Layouts:
  - Invoice List, Invoice Detail, Invoice PDF (on InvoiceLine) and Charge List.
  - Hidden zz\_Invoice, zz\_InvoiceLine, zz\_Charge and zz\_Payment.
  - Charges and Invoices tabs on Account Detail, and a Charges tab on Ticket Detail.
- Privileges for the four roles.
- The generator adds 6 charges, 4 of them approved through `Charge - Approve`. It creates no invoices.
- Anchor codes CHG and INL added to `.adk/standards/naming.md`.

Every batch was dry-run first and read back from a fresh process.

**Developer decisions** (the issue's recommendations, all accepted)

- **Covered and Hours time appears on the invoice as $0 lines**, so the client sees the work the plan paid for.
- **Taxes:**
  - Plan fee and overage lines are not taxable.
  - Time and charge lines copy the catalog item's IsTaxable.
  - Every line copies the account's TaxRate.
- **Month-end scope.** For the month given (by default last month), it bills:
  - each agreement period that ends in it;
  - Approved time with no agreement, and Approved charges, dated on or before month end.

  An account with Draft or Submitted time dated in the month is skipped (5010), and so is one with nothing to bill (5011). Each account bills in its own transaction, so one failure doesn't stop the others.
- **Dates and numbers:**
  - InvoiceDate is the last day of the billed month.
  - DueDate = InvoiceDate + PaymentTermsDays, set at posting.
  - Numbers run INV-1001 and up, taken from Setting::NextInvoiceNumber at posting, inside the transaction.
- **Invoices are deleted only by script, and only a Draft.** No role has the delete privilege. SCHEMA.md's cascade note and Locks row are updated.
- **Void is refused when the invoice has payments** (5031).
- **Reopening a period** (by void or delete) keeps any next period already created and does not undo Expired.
- **SentAt** exists but nothing sets it yet.
- **Error codes 5000–5099** belong to billing. `Billing - Bill Account` takes a test-only `testFailAfter` parameter that reverts with 5099 once that many sources are marked Billed.

**Design notes**

- **A period's invoice** carries a plan fee line, plus an overage line when the approved Hours time is over the allowance. Overage is charged at the plan's overage rate. Closing the period writes HoursUsedFinal, OverageHours, OverageAmount and ID\_Invoice.
- **The next period is created** when the agreement is Active, EffectiveEnd is after the period end, and no next period exists. An Active agreement whose EndDate is on or before the period end becomes Expired.
- **Every line records exactly one source.** LineType's validation requires exactly one of ID\_AgreementPeriod, ID\_TimeEntry and ID\_Charge. Each billed source gets its ID\_InvoiceLine and a StatusHistory row.
- **Totals:**
  - Line totals and tax are stored calculations.
  - The invoice's SubTotal, TaxTotal and InvoiceTotal are written by script at month-end and fixed at posting.
  - AmountPaid\_c and BalanceDue\_c are unstored.
- **Release Sources** runs inside its caller's transaction. Void and Delete Draft both use it.
  - It returns time and charges to Approved and clears their line links.
  - It reopens the period and clears its final fields.
  - A voided invoice keeps its lines as a record of what was billed.
- **Server compatibility:**
  - Month-end uses only server-safe steps (New Window, no dialogs), so it can run as a FileMaker Server schedule with an empty parameter.
  - Save PDF writes to the temporary path and inserts the file through a variable.
- **Payments:**
  - The method must be in PaymentMethod.
  - A Card reference with 13 or more digits is refused (5043), so card numbers are never stored.
  - The invoice becomes Paid when the balance reaches 0.
- **Roles:**
  - Technician and Dispatcher create charges and edit or delete Pending ones. They don't see invoices or payments.
  - Billing and Manager also edit Approved charges (UnitPrice included) and run every billing script.
  - Invoice, InvoiceLine and Payment are view-only for every role. Billed time and charges can't be edited by any role, whatever the layout.

**Findings**

- **Sample dates are relative to today.** The generator dates agreements from the run date, so run on 2027-01-01 its periods start in January 2027 while its time and charges fall in December. December work then counts against January periods (the Phase 4 rule), and a December month-end bills only no-agreement time and charges. This follows from the design; it is not a defect.
- **After a custom Revert Transaction, Get ( LastErrorDetail ) is empty**, so a message set only on the Revert step is lost. Each script now sets $message before reverting and keeps it after the commit when the detail is empty. The 7 post-commit steps and the test hook were fixed during testing.
- **`adk script run` needs `--file Coverline.fmp12`** when another file is open in FileMaker Pro. JSON parameters with spaces pass cleanly from bash, where PowerShell splits them.
- **FileMaker SQL** rejects a subquery in FROM (8310) and `SUBSTRING ( x FROM 1 FOR n )`. Test queries use COUNT against COUNT(DISTINCT) instead.
- **Layout and privilege read-backs:** field objects need `"label":""` to avoid automatic labels. A privilege read leaves out entries that equal the set's defaults.
- **More Phase 3 width issues** to fix with Take ticket: the Account Detail Tickets portal reaches about 1,101 points.

**Tests** (run through `adk script run`; checks by ExecuteSQL)

| Case | Expected | Actual |
| --- | --- | --- |
| SCHEMA case: A-1001, January 2027 (fee 900, 12.5 of 10 hours at 140 overage, on-site 120 min discounted 10%) | $1,520.00 before tax | 1,520.00: fee 900 + overage 2.5 × 140 = 350 + 2 × 135 = 270, five $0 Hours lines; period Closed 12.5 / 2.5 / 350; February period created |
| Forced error after the first source (A-1002, `testFailAfter` 1) | 5099; no invoice, nothing billed, period Open | 5099 "Forced test failure after 1 billed sources."; state identical before and after |
| Month-end for January run twice | Second run adds nothing; no source on two lines | Run 1: 6 drafts. Run 2: 0 drafts. 14 time lines / 14 entries, 3 / 3 charges, 5 fees / 5 periods; every invoice's lines sum to its subtotal |
| Post, then Save PDF | Number, due date, PDF stored | INV-1002 (counter left at 1002 by the smoke tests), due 2027-03-02, PDF in InvoicePDF |
| Void without, then with a reason | 5032, then time Approved and period Open | 5032; then 6 released, period Open with finals cleared, February period kept |
| Re-bill A-1001 | $1,520.00 again, no duplicate period | 1,520.00; nextPeriodCreated false |
| Delete Draft (A-1003); Delete Draft on a Posted invoice | Invoice and lines gone, entry Approved; 5021 | Gone, no orphan lines, Draft → Deleted history, entry Approved; 5021 |
| Payments on INV-1003 ($890.20) | 100 leaves 790.20; card number, overpayment and bad method refused; rest gives Paid | 790.20; 5043, 5041, 5042; Paid, balance 0, Posted → Paid history |
| Void a paid invoice | 5031 | 5031 |
| Month-end with no parameter (as the schedule runs it) | Bills last month | December 2026: 1 draft (A-1003, the released entry), dated 2026-12-31 |
| Billed lock | No role edits Billed time or charges | Record privileges allow edits only for Draft or Submitted time and Pending or Approved charges |

Earlier smoke tests also passed:
- A December run skipped A-1006 for Draft time.
- AG-1004 expired, and Cancelled AG-1005 got no next period.
- Delete Draft released its sources and reopened the period.

Afterwards the test scripts were deleted. A generator run with `replace` restored 17 time entries and 6 charges with no invoices. Setting::NextInvoiceNumber is back to 1001.

**Manual step for the developer:** create the FileMaker Server schedule that runs `Billing - Run Month End` with no parameter on the 1st of each month. It creates drafts only.

## 2027-01-01 — Phase 6: AI triage, similar tickets and reply drafts (#15)

**Built** (in Coverline.fmp12):
- Tables KnowledgeArticle and AILog, each with the five standard fields. Setting gains AITextProvider, AITextModel, AIEmbeddingProvider and AIEmbeddingModel. Configuration gains AITextAPIKey and AIEmbeddingAPIKey.
- Value lists ArticleStatus, RequestType (Triage, Similar tickets, Reply draft, Embedding), AIOutcome and AIProvider.
- Occurrences `TKT_AILog` (newest first), `KBA_Ticket_Source`, `KBA_Staff_Author`, `AIL_Ticket` and `AIL_Staff_Reviewer`. Anchor codes KBA and AIL were added to SCHEMA.md and `.adk/standards/naming.md`; CHG and INL were added to SCHEMA.md's anchor list, where Phase 5 had missed them.
- Hidden, full-access, dialog-free scripts:
  - `AI - Configure`, `AI - Log Request` and `AI - Save Settings`.
  - `AI - Suggest Triage`, `AI - Accept Triage`, `AI - Draft Reply` and `AI - Review Suggestion`.
  - `AI - Find Similar`, `AI - Embed Record` and `AI - Embed Backlog`.
  - `Article - New From Ticket` and `Article - Change Status`.
  - `Setup - Clear Secrets`.
  Each button has a matching `UI` script.
- `Ticket - Add Note` takes an optional `aiLogId`. The note and the reply draft's Accepted or Edited outcome are saved in one transaction.
- Layouts:
  - An AI tab on Ticket Detail with four buttons and the ticket's AI log. Billing doesn't see it.
  - "Write article" (Resolved or Closed tickets) and "Knowledge base" buttons on Ticket Detail.
  - Similar Tickets and Similar Articles (card windows), Knowledge Article List and Detail, and AI Log List. AI Log List holds the Set up AI, Embed backlog and Clear AI keys buttons for Managers.
  - Hidden zz\_KnowledgeArticle and zz\_AILog.
- Privileges for the four roles.
- The generator adds 6 articles from resolved sample tickets (4 Published, 1 Draft, 1 Retired) through `Article - Change Status`. It fills in the Setting AI providers and models when they are empty, and creates no embeddings or AI log rows. Replace clears AILog and KnowledgeArticle.

Every batch was dry-run first and read back from a fresh process.

**Developer decisions**

- **Providers:** Anthropic writes text (`claude-haiku-5-5`). OpenAI makes embeddings (`text-embedding-3-small`). `AI - Configure` and `AI - Save Settings` refuse Anthropic as the embedding provider.
- **API keys are stored in Configuration.** This is a deliberate exception to BUILD_BRIEF rule 8 and to SCHEMA's "keys don't belong in Setting".
  - A Manager types the keys into a masked dialog (Set up AI).
  - Every privilege set has no access to the key fields, so `AI - Save Settings` (full access) writes them. It was added beyond the plan for that reason.
  - Before the .fmp12 is shared or uploaded, a Manager runs Clear AI keys (`Setup - Clear Secrets`).
  - The risk stays inside the .fmp12: it isn't tracked in git, and Save a Copy as XML carries no record data.
  - The agent never read, printed or selected the key fields. Tests checked them with IS NULL counts only.
- **Model names are Setting fields**, so a model can change without a script edit.
- **Embedding calls are logged** as RequestType "Embedding": Accepted on success, Failed with the provider's error otherwise.
- **Accepted defaults:**
  - Error codes 5150–5164.
  - Triage suggests Category and Priority only. Accepting reruns `Ticket - Set Due Times` when Priority changes.
  - Similar search returns at most 5 results, with a threshold of 0.5.
  - No AI runs on triggers or when a record loads. Text requests time out after 30 seconds and embeddings after 15.
  - Embeddings come from `AI - Embed Backlog` (Manager button, or a FileMaker Server schedule). A record published or resolved since the last run isn't searchable until the next run.
  - Technician and Dispatcher write and edit Draft articles. Managers also edit Published ones, and publish and retire.
- **AI rules kept:**
  - No tool definitions and no agentic mode on any AI step (checked across all 13 AI steps).
  - AI output reaches only Ticket Category and Priority (after Accept) and note text (after the technician adds it).
  - The instructions forbid prices, coverage, contracts and billing.

**Findings**

- **Anthropic refuses `temperature` for `claude-haiku-5-5`** ("temperature is deprecated for this model"). Both text steps now leave it unset.
- **Record loops need error capture on.** With error capture off, Go to Record [Next; Exit after last] raises 101 on the last record. `adk script run` then reports "Record is missing" instead of the script's result, although the script finishes. Embed Backlog and Find Similar now keep error capture on through their loops.
- **Perform Semantic Find's saved result** is a JSON array of `{"recordId", "similarity"}`. Find Similar matches each result by Get ( RecordID ), rounds to 4 places, and returns the similarity as a JSON number.
- **TokensIn and TokensOut are estimates** from GetTokenCount, shown by FileMaker 26 as GetTokensCount, because the AI steps don't return usage.
- **Role account names:** the developer renamed the test accounts to manager, dispatcher, billing and technician. Staff::AccountNameFM must match Get ( AccountName ), so the generator now gives the first staff member of each role (Rosa, Dev, Mei, Tomas) the role as its account name. Lena and Sam keep generated names and have no account.
- **Phase 3 width issues still stand:** Take ticket on Ticket Detail reaches 1,070 points, the Account Detail Tickets portal about 1,101, and Ticket List about 1,335. The Phase 6 objects all end at 980 or less.

**Tests** (run through `adk script run`; checks by ExecuteSQL; T-9001 was a temporary fictional ticket, "Outlook keeps prompting for my password", opened as Software / Low)

| Case | Expected | Actual |
| --- | --- | --- |
| Not set up | 5150 | 5150 "AI isn't set up: text API key, embedding API key missing." |
| Triage on T-9001 | Pending row with clean JSON; ticket unchanged | Email / Normal with a one-line reason; Pending row; Category, Priority and ModifiedAt unchanged |
| Accept triage; accept again | Ticket updated, due times recalculated, Accepted with reviewer; then 5154 | Email / Normal, resolution due moved from Jan 14 to Jan 8; Accepted with FinalText and reviewer; second accept 5154 |
| Reject triage | Rejected; ticket unchanged | Rejected with reviewer; ticket unchanged |
| Reply draft added unchanged / edited / cancelled | Accepted / Edited with FinalText / Rejected, no note | Accepted with 1 linked note / Edited with FinalText (342 characters) and 1 note / Rejected with 0 notes. FirstResponseAt set by the first reply |
| Embed backlog | Resolved or Closed tickets and Published articles embedded, Embedding rows logged | 7 tickets and 4 articles, 11 Accepted rows; next run 0 |
| Publish an article, then run the backlog twice | 1 article, then 0 | 1, then 0 |
| Find similar tickets from T-9001 | Related resolved Outlook ticket first | T-1001 "Outlook keeps asking for a password", 0.7146 (the only one at 0.5 or above) |
| Find similar from T-1001 | T-1001 excluded | 0 results |
| Find similar articles from T-9001 / T-1015 | Published articles only | Outlook article 0.8079 / "Locked out after a password change" 0.7018 |
| "This helped" | Log Accepted | Accepted |
| Provider failure (model set to a name that doesn't exist, then restored) | Failed rows with ErrorCode; ticket still works | Triage and Reply draft Failed with 882 ("model: claude-no-such-model-9"); status New → Assigned and Add Note succeeded |
| Real provider outage (no credit on either account, before the test run) | Failed rows, nothing written | Triage and 23 Embedding attempts Failed with 882 and the provider's message; no ticket or embedding written |
| Articles | Draft from a resolved ticket; 5162 unresolved; 5161 bad move | Draft from T-1020 with Problem/Fix body; 5162; 5161 Draft → Retired; Draft → Published with history |
| Privileges | Key fields no access in every role; Billing runs no AI or Article script | noAccess ×2 in all 4 roles; Billing 23 of 23 noAccess; Technician and Dispatcher blocked from backlog, settings, clear keys and article status |
| Clear Secrets | Both keys empty; AI - Configure 5150 | 1 of 1 empty for each key; 5150 |

Afterwards the test scripts were deleted. A generator run with `replace` restored the sample data: 6 articles (4 published), no AI log rows and no embeddings.

**Manual steps for the developer:** re-enter the two keys through Set up AI, and run Embed backlog before testing Similar tickets. Optionally, add a FileMaker Server schedule for `AI - Embed Backlog`. Run Clear AI keys before sharing the .fmp12.

## 2027-01-01 — UI standard: card layouts for input (#15)

**Why:** Show Custom Dialog couldn't do what Set up AI and reply drafts needed: pop-ups to enforce providers and models, a reliably hidden key box, and room for a full reply. The developer made card layouts the standard from now on.

**Developer decisions**

- **Cards for input, dialogs for messages.** Anything the user types or picks goes on a card layout. Show Custom Dialog is kept for messages and yes/no confirmations.
- **Temporary inputs are globals, cleared after use.** Each lives on the table its value ends up in, named after the target field plus `_g`, following `Ticket::TicketStatusNew_g`. The UI script clears them on every way out.
- **Fixed choices are value lists**, shown as pop-ups, never free text. Stored fields validate against the same list where they can.
- **AI lists hold only the tested pair:**
  - Text: Anthropic, with claude-haiku-5-5, claude-sonnet-5-6 or claude-opus-5-6.
  - Embeddings: OpenAI, with text-embedding-3-small or text-embedding-3-large.
  - A provider's models are in a list named AITextModel or AIEmbeddingModel plus the provider.
  - Adding a provider later takes a value list, a stacked pop-up with a hide condition, and a test.
- **All 10 input dialogs were converted**, in 8 UI scripts.

**Built** (in Coverline.fmp12):
- 14 globals:
  - TicketNote::NoteBody\_g, Ticket::Resolution\_g, StatusHistory::ChangeNote\_g.
  - Invoice::VoidReason\_g and MonthEnd\_g.
  - Payment::PaymentAmount\_g, PaymentMethod\_g and ReferenceNumber\_g.
  - Four Setting AI provider and model globals, and Configuration::AITextAPIKey\_g and AIEmbeddingAPIKey\_g.
- Value lists AITextProvider, AIEmbeddingProvider, AITextModelAnthropic and AIEmbeddingModelOpenAI. AIProvider was deleted. Setting::AITextProvider and AIEmbeddingProvider validate against their lists.
- Seven cards in a Cards layout folder, hidden from the Layouts menu:

  | Card | On |
  | --- | --- |
  | AI Setup Card: pop-ups, and the key boxes as concealed edit boxes | Setting |
  | Ticket Note Card: a scrolling note box, and an AI-draft banner | Ticket |
  | Ticket Status Card: a resolution box shown only when resolving, and an optional note | Ticket |
  | Time Return Card | TimeEntry |
  | Month End Card: a drop-down calendar | Invoice |
  | Invoice Void Card | Invoice |
  | Payment Card: method pop-up on PaymentMethod | Invoice |

- Scripts:
  - New: `Card - Respond`, which every card button runs with the Resume option, and `AI - Read Settings`, which reports whether each key is stored and never returns a key.
  - The 8 UI scripts open their card and pause until a button is clicked. On submit they call the same core script. If it refuses, they show why over the card and wait again, keeping the input.
  - `AI - Save Settings` refuses a provider or model outside its list (5164). `Setup - Clear Secrets` also empties the key globals.
- Privileges:
  - Technician and Dispatcher: the ticket cards and their globals.
  - Billing: the time, void, payment and month-end cards and their globals.
  - Manager: all seven cards and every global, including the key globals (no access for the other roles).
  - AI - Read Settings: no access except for Manager.
- `.adk/standards/patterns.md` has a "Card layouts for input" section, and naming.md the `<Subject> Card` rule.

Every batch was dry-run first and read back from a fresh process. The checks covered 20 schema items, 59 card objects, 11 scripts (the only difference was the default `dimParentWindow`, which a read leaves out), and 324 privilege entries with nothing else changed.

**Tests** (core scripts through `adk script run`; a paused card needs a person, so the card flows are the developer's retest)

| Case | Expected | Actual |
| --- | --- | --- |
| AI - Read Settings | Providers, models and stored flags; no key | Anthropic / claude-haiku-5-5, OpenAI / text-embedding-3-small, both flags true |
| Save: an OpenAI model with Anthropic for text | 5164 | 5164 |
| Save: an unlisted provider (Cohere) | 5164 | 5164 |
| Save: Anthropic for embeddings | 5164, with its own message | 5164 "Anthropic doesn't make embeddings. Choose OpenAI for embeddings." |
| Save: a misspelled model; an empty model | 5164 | 5164 each |
| Save valid settings with blank keys (switched to claude-sonnet-5-6, then back) | Saved; keys kept | "AI is set up…" both times; both keys still stored |
| No input dialogs left | 0 | 0; all 8 UI scripts pause on their card |

`Setup - Clear Secrets` was not rerun, because it would empty the keys the developer had just entered. Its change is two Set Field steps ahead of the logic that passed earlier, and the read-back matched.

**Finding:** FileMaker places a global on a layout whose table is unrelated and warns about it. That's expected, because a global needs no relationship.

## 2027-01-02 — Still Water theme and Ticket Detail (#17)

**Why:** The developer chose the Still Water design (`docs/still-water-theme-guide.pdf`). This work builds it as a FileMaker theme and applies it to Ticket Detail and the two cards it opens. Later layouts reuse the theme.

**Developer decisions**

- **Navigation is modular.** No button carries its own Go to Layout; a few parameter-driven scripts and one module map do it all ("Navigation and UI actions" in patterns.md).
- `Nav_Modules` builds its JSON with JSONSetElement. A literal JSON string was considered and rejected.
- The top navigation has working module buttons. Both cards were restyled, and a Log time flow was added.
- Long notes and AI log responses show a preview with a "Read all" popover. Durations stay in the "1 h 0 min" form.
- The hand-drawn SVG icons don't render properly in FileMaker, so they are left out of the repository. The icons on the layouts are stored in the file's image library; the developer will replace them with FileMaker-compatible ones.

**Built** (in Coverline.fmp12):
- **Theme:** Still Water, with 39 named styles and 376 slots, written by `ui/still-water/build_theme.py`. It is not the file's default theme.
- **Custom functions:** `Nav_Modules`, `Nav_LayoutName`, `Nav_CanOpen`, `SLA_State` and `SLA_StepsUsed`.
- **Table occurrences:** `TKT_Agreement_Plan`, `TKT_TimeEntry_Staff`, `TKT_TimeEntry_CatalogItem` and `TKT_Charge_CatalogItem` (SCHEMA, Relationships).
- **Scripts:**
  - `Nav - Go to Module` and its UI script, `Nav - Go to Record UI`, `UI - Show Panel`, `UI - Refresh` and `Time - New Entry UI`.
  - All of them are open to every role, except `Time - New Entry UI`, which Billing can't run.
- **Ticket Detail** was rebuilt in place (id 29), so its references and privileges kept working.
  - Layout: 1440 wide, with a top navigation part, a header with the actions, and three columns.
  - Left column: the client card.
  - Middle column: the description, and a work area of five panels (Conversation, Timeline, Time, Charges, AI).
  - Right column: the resolution deadline and the details.
  - Every button's script, parameter and hide formula was carried over, as were both object triggers.
  - Billing sees plain-text twins in place of fields it can't edit, and locked time and charge rows show the same way.
- **Cards:** Ticket Status Card (560×332) and Ticket Note Card (640×480) use the theme's white `part-card` body. They gained a line saying what will happen or who will read the note. The New Window sizes changed in `Ticket - Change Status UI`, `Ticket - Add Note UI` and `AI - Draft Reply UI`.
- **Lab:** a hidden `zz_Theme Lab` layout tested eight risky techniques before the build and was then deleted.

**Changed from the plan**

- **No `Time - New Entry` core script.** TimeEntry validation requires an hourly service and Minutes above 0, so a blank Draft created by a script would be refused. Log time instead opens the Time panel and goes to the portal's new-entry row.
- **No OnRecordLoad trigger.** Deadlines recalculate through the card's Refresh button.
- **Limited modules have their own bars.** Invoices and AI log are separate one-segment bars, hidden with `Nav_CanOpen`, because a segment can't be hidden on its own.
- **Left out:** Settings has no module yet, because it has no layout.
- **Closed tickets aren't made read-only,** because SCHEMA doesn't lock them.
- **Billing doesn't see actions it can't run.**
- **Not built:**
  - Email and phone are shown as text, not links.
  - The AI suggestion card and the "AI unavailable" notice.

**Manual steps in Pro** (done by the developer):
- The Active Segment calculations on both tab bars.
- Moving the popover contents below the title bar.
- Padding on btn-secondary and btn-link, which was then copied back into the generator.

**Tests**

| Check | Expected | Actual |
| --- | --- | --- |
| `Nav_` and `SLA_` calculation tests (rerun at the end) | 31 pass | 31 pass, including pauses and the Friday 16:30 case |
| `Nav - Go to Module` with an unknown or empty module; `UI - Show Panel` with no such panel | 5470; 5472 | 5470; 5472 |
| Nav roles against layout privileges, in 4 roles | 0 mismatches | 0 |
| Theme as stored against the generated CSS | 0 differences | 0 (376 slots, 39 styles) |
| Each layout batch read back from a fresh process | No differences; calculations valid | Met for all 7 batches and both cards |
| Developer screenshots | Full Access, Manager, Technician and Billing; every tab; both cards | Passed after the fixes below |
| Log time | Opens the new-entry row; saves as Draft | Confirmed by the developer |
| Times on note rows, from a layout calculation | Each row shows its own time | Confirmed by the developer |

Fixed after the screenshots:
- A long email was clipped.
- The paused-deadline line read "left" for a ticket paused after its due time; it now reads "overdue".
- Empty portal rows drew divider lines.
- Money showed without its currency format.
- Billing's Site and Asset were blank.
- The cards scrolled, because their layout width was still 1024.

**Findings**

- **Resolved pauses the clock too:** `Ticket - Change Status` sets PausedAt on resolve. The details card's "Clock paused" counts an open pause only while the ticket waits on the client.
- **The deadline meter counts wall-clock time,** so it is approximate for business-hours agreements. The stored due times stay exact.
- **One failed op rolls back its whole run,** including the ops that reported ok.
- **A part can take only a style from the layout's current theme.** Switch the theme first, and grow a part before moving objects below its old edge.
- **FileMaker draws a portal row's border in empty rows.**
- **A card window scrolls unless the layout width matches it.**
- **Go to Field takes the first visible copy of a field,** so one field can appear twice with opposite hide formulas.
- **Open:** the status pop-up's global (`TicketStatusNew_g`) showed a stale "Resolved". `Ticket - Change Status UI` clears it as its first step. The likely cause is the global's stored starting value, and that is waiting on the developer's sign-out test.

## 2027-01-02 — Ticket List in Still Water; nav bar on every module layout (#19)

**Why:** After #17, Ticket Detail's nav bar reached every module, but none of those layouts could get back, and all of them were still on the old themes at 1024 wide. This work gives every module layout the nav bar, and rebuilds Ticket List as the first screen of the guide's List pattern.

**Developer decisions**

- The next full restyle is **Ticket List**. Every other module layout gets the theme and the nav bar now, and keeps its contents on the default styles until its own pass.
- **A search box** on Ticket List, backed by a new global, `Ticket::Search_g` (added to SCHEMA first).
- **Filters:** Open, Mine, Unassigned, Overdue and All.
- **The nav bar opens Ticket List on Open tickets.** Ticket Detail's "Ticket list" button keeps the found set, so Previous and Next keep working.

**Built** (in Coverline.fmp12):
- **Field:** `Ticket::Search_g`, a global text field. All four roles can modify it, though Billing can't edit ticket records.
- **Theme:** two new styles, `row-link` and `part-row`. Still Water now has 41 styles and 385 slots.
- **Scripts:**
  - `Ticket - Show List {"filter":"open|mine|unassigned|overdue|all|search"}`: no dialogs. It finds, sorts, sets `$$TICKET_FILTER` and returns `{filter, count}`.
    - Mine looks up the account's Staff record with ExecuteSQL.
    - Overdue leaves out Waiting on client, because that status pauses the clock.
    - Open filters sort by resolution due time, with blanks last. All and Search sort by newest opened.
    - A find with no matches shows an empty list, not the old found set.
  - `Ticket - Search UI`: the search field's OnObjectSave trigger.
  - Every role can run both, with no privilege change needed.
- **Navigation:**
  - `Nav_Modules` gained `detailLayoutId` for tickets, accounts, agreements, invoices and the knowledge base.
  - The tickets entry gained `onArrive` and `arriveParam`.
  - `Nav - Go to Module` takes `view` and `keepFoundSet`.
  - New codes: 5474 (no detail view), 5475 (unknown filter) and 5476 (not on a Ticket layout).
- **Buttons moved to `Nav - Go to Module UI`:**
  - Agreement List, Invoice List and Knowledge Article List "Open" now open the detail view.
  - Invoice Detail, Knowledge Article Detail and Ticket Detail's list buttons keep the found set.
- **Nav bar on 12 layouts:** Account List and Detail, Plan Detail, Agreement List and Detail, Time List, Invoice List and Detail, Charge List, Knowledge Article List and Detail, and AI Log List.
  - Each took Still Water, a width of 1440, and a 44-pt `part-nav` top part with its own module active.
  - Their existing objects moved down 44 pt, keeping their ids, actions and hide formulas.
- **Ticket List** was rebuilt in place (id 28):
  - the nav bar, then a header with the title and count, New ticket (hidden for Billing), the filter tabs and the search field;
  - 44-pt read-only rows, with status and priority pills, the assignee and a state-coloured resolution deadline;
  - a whole-row click that opens the ticket.
  - The old edit boxes, Open button and current-record indicator are gone.

**Changed from the plan**

- **`Ticket - Show List` was built with the navigation scripts,** because `onArrive` needed it to exist.
- **Two more error codes** (5475 and 5476) sit in the navigation and UI range, because the list script is a UI action.
- **A stored "Primary" style was mapped to `btn-primary`** when the layouts switched theme, because Still Water has no style called "Primary".
- **Account Detail's three Go to Related Record buttons stay as they are** until the Accounts pass. They move to another table, which `Nav - Go to Module` doesn't do.

**Manual step in Pro** (done by the developer): the filter tabs' Active Segment calculation on `$$TICKET_FILTER`.

**Tests**

| Check | Expected | Actual |
| --- | --- | --- |
| Theme as stored against the generated CSS | 0 differences | 0 (385 slots, 41 styles) |
| Privileges read back | Only `Search_g` added, in 4 roles | Met |
| Script read-backs | 0 mismatches | 0 |
| `Nav_Modules` detail ids, through `Nav_LayoutName` | All 5 resolve | All 5 resolve |
| `Nav - Go to Module` with `view: detail` | 0 for 5 modules; 5474 for time | Met |
| `Ticket - Show List` counts against ExecuteSQL with the same rule | open 13, mine 0*, unassigned 3, overdue 2, all 20 | Met |
| `Ticket - Show List` with an unknown filter | 5475 | 5475 |
| Nav layouts read back from a fresh process | 432 objects unchanged except the 44-pt move; layout settings unchanged | Met** |
| Ticket List read back | 29 objects as sent; 37 of 37 calculations valid | Met |
| Developer testing | Filters, search, row click and back to the same set; Mine; Billing view; nav bar on other layouts | Confirmed by the developer |

\* The CLI account has no Staff record, so the script test covers the empty path. The developer tested Mine as a staff account.
\*\* Portal children read 1 pt up and left in absolute bounds, because Still Water's portals have no border. Their positions inside the portal are unchanged.

**Findings**

- **Adding a part moves the parts but not the objects.** Move the objects in a second op, from the lowest upward, or one can land inside a portal or tab panel that hasn't moved yet, and the op is refused.
- **A Perform Script button action needs `onError`,** or FileMaker warns that it doesn't recognise the action.
- **Default styles in the new theme** (seen on Account Detail) leave fixes for each module's own pass:
  - the tab control's larger font;
  - labels that sit about 4 pt above their fields' text;
  - flag fields shown as plain edit boxes;
  - one-line notes;
  - alternating fill in empty portal rows.
