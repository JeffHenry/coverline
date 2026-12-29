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
