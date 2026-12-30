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
