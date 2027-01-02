# Project naming rules: Coverline

These rules are applied after the universal baseline. Each rule here replaces the
baseline's rule for the same kind of element; every baseline rule not named here
still applies. Source: SCHEMA.md (Conventions, Relationships) and BUILD_BRIEF.md
(Scripting standards).

## Housekeeping fields

- Every table has exactly five standard fields, replacing the baseline's
  `recCreate…`/`recModify…` fields:
  - `ID` — Text; auto-enter calculation `Get ( UUID )`; validation unique and not
    empty, always validated, strict; modification prohibited; indexed.
  - `CreatedAt` — Timestamp; auto-enters the creation timestamp; modification
    prohibited.
  - `CreatedBy` — Text; auto-enters the creation account name; modification
    prohibited.
  - `ModifiedAt` — Timestamp; auto-enters the modification timestamp;
    modification prohibited.
  - `ModifiedBy` — Text; auto-enters the modification account name; modification
    prohibited.
- These five come first in the table's field order, in the order above.

## Fields

- Field names are PascalCase with no spaces or underscores, except the key prefix
  and the suffixes below: `AccountName`, `PaymentTermsDays`.
- Suffix `_c` marks an unstored calculation and `_g` a global. A stored field, a
  stored calculation included, takes no suffix. This replaces the baseline's
  `_calc`, `_unstored` and `_global`.
- Booleans start with `Is` or `Can` and hold 1 or empty: `IsActive`,
  `CanApproveCharges`.
- Never name a field with a bare SQL reserved word, such as `Date`, `Order`,
  `Time`, `Timestamp`, `Year`, `Value`, `Group` or `Key`. Qualify it with what it
  is about: `WorkDate`, `PaymentDate`. Status and type fields are always qualified
  the same way: `TicketStatus`, `AssetType`.

## Keys

- A foreign key is `ID_` plus the target table name: `ID_Account`.
- When a table holds more than one key to the same table, or the key's role is not
  obvious, add the role after the table name: `ID_Staff_Manager`,
  `ID_Agreement_Prior`, `ID_Contact_Billing`.
- Foreign keys are Text and indexed.

## Table occurrences

- Anchor-buoy. The anchors are the occurrences that working layouts sit on, and
  each keeps its base table's name: `Account`, `Ticket`.
- Each anchor has a three-letter code: Account `ACC`, Agreement `AGR`, Ticket
  `TKT`, TimeEntry `TIM`, Invoice `INV`, Plan `PLN`, Charge `CHG`, InvoiceLine
  `INL` (the anchor of the Invoice PDF layout), KnowledgeArticle `KBA` and AILog
  `AIL`. A table without a code has no
  working layout and its occurrence is never an anchor.
- A buoy is named `<anchor code>_<Table>`: `TKT_Asset`, `ACC_Contact`. When two
  buoys of one anchor reach the same table, add the purpose after the table:
  `TIM_Agreement_OnWorkDate`.
- A buoy reached through another buoy chains the tables: `TKT_Asset_Site`.
- The Configuration table has code `CFG`. It is never a working layout's anchor;
  its occurrences start filter relationships, and the purpose follows the table:
  `CFG_Staff_Active`.
- A self-join that a field's validation uses to find duplicates hangs off the
  table's base-named occurrence and is named `<Table>_Duplicate<What>`:
  `PlanCoverage_DuplicateItem`, `Site_DuplicateBillingAddress`. Nothing but that
  validation uses it.

## Custom functions

- The name says what the function returns, not how. Parameters are
  `lowerCamelCase` and named for their meaning. Restated from the baseline,
  because this section replaces it.
- A family of functions shares a prefix followed by an underscore.
- `SQL_` builds ExecuteSQL text. `SQL_TableName ( field )` and
  `SQL_FieldName ( field )` return the occurrence name and the field name of the
  field passed, in double quotes. See "ExecuteSQL" in patterns.md.
- `Nav_` describes the modules: `Nav_Modules`, `Nav_LayoutName ( layoutId )` and
  `Nav_CanOpen ( module )`. `SLA_` works out deadline state: `SLA_State` and
  `SLA_StepsUsed`. See "Navigation and UI actions" and "UI theme: Still Water" in
  patterns.md.

## Scripts

- Script names are `Module - Action`, where Module is the table or area the script
  belongs to and Action starts with a verb: `Time - Approve Entry`,
  `Billing - Run Month End`.
- Parameters are not carried in the name. They are documented in the script's
  header `Parameters:` line. This replaces the baseline's signature-in-name rule.
- A button script that shows dialogs around a dialog-free logic script has the
  logic script's name plus ` UI`: `Setup - Generate Sample Data UI`. The logic
  script is hidden from the Scripts menu.
- A script trigger's script follows the same rule: `Ticket - Open UI` runs
  `Ticket - Open` on OnRecordCommit. A trigger script returns True or False, never
  the JSON result shape, because FileMaker reads that result as False and cancels
  the event.
- The `Nav` and `UI` modules hold the shared navigation and panel scripts
  (`Nav - Go to Module`, `UI - Show Panel`). A layout reuses them rather than
  adding scripts of its own.

## Layouts

- Utility and script-context layouts use the prefix `zz_` followed by the table
  occurrence name, and are hidden from the Layouts menu: `zz_Ticket`.
- Card layouts that collect input are named `<Subject> Card` (`Ticket Note Card`,
  `Payment Card`), kept in the `Cards` layout folder, and hidden from the Layouts
  menu. Their buttons run `Card - Respond`; see "Card layouts for input" in
  patterns.md.

## Layout objects

- Name only the objects something refers to: a script, a `Go to Object`, a hide
  formula such as `isFrontPanel`, or an edit that finds an object by its name.
  Names must be unique within a layout.
- Name an object after what it is for, in `lowerCamelCase` after a type prefix:
  `btn` button, `fld` field, `txt` text with a calculation, `ico` icon button,
  `tab` tab segment, `tabs` tab bar, `pnl` slide or tab panel, `slide` slide
  control, `portal` portal. Examples: `btnLogTime`, `fldStatusNew`,
  `txtSLAHeadline`, `pnlTime`, `portalNotes`.
- A variant of an object adds its distinguishing part after an underscore or a
  suffix: `icoSLA_paused`, a nav segment `nav_<moduleKey>`, Billing's tab bar
  `tabsWorkB`, a portal's row divider `lineRow_<portalId>`.
- A list's filter segments use `flt` plus the filter, such as `fltOpen` and
  `fltUnassigned`, on a tab bar named `tabsFilter`. Each list's rows share one
  click target, `btnRowOpen`.
- Theme style names are lowercase, with a family prefix and a hyphen: `t-body`,
  `btn-primary`, `part-card`. The families are listed in "UI theme: Still
  Water" in patterns.md.
