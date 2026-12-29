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
