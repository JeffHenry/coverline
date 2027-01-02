# Project patterns: Coverline

Each `##` section here replaces the baseline section with the same heading,
entirely. Every baseline section not named here still applies.

## Script results

A script that reports back exits with a JSON object of this shape:

```json
{ "error": 0, "message": "", "data": { } }
```

- `error` — always present. `0` on success; otherwise the FileMaker error number,
  or a custom code from 5000 to 5499 for a business-rule refusal.
- `message` — always present. Text for a human; `""` on a plain success.
- `data` — present only when the script has a payload, always as an object:
  `{ "error": 0, "message": "", "data": { "invoiceId": "…" } }`. Never put payload
  keys beside `error` and `message`.

Callers decide success on `error` alone. A script with nothing to report returns
`{ "error": 0, "message": "" }`, so every result can be read the same way.

## Script commenting headers

Every script opens with a comment header. Four things belong in it, because they
are the four a caller cannot work out from the script body:

| Line | Content |
|------|---------|
| 1 | Comment: `Purpose: {one sentence on what the script does}` |
| 2 | Comment: `Context: {the layout or table occurrence the script expects}` |
| 3 | Comment: `Parameters: {the expected JSON parameter, or "none"}` |
| 4 | Comment: `Returns: {the JSON result, per "Script results"}` |
| 5 | Comment: *(blank)* |
| 6 | Allow User Abort [ Off ] |
| 7+ | *(the script body)* |
| last | Exit Script [ *result* ] |

- **Context is the line most often left out and most often needed.** Say which
  layout or table occurrence the script expects, or that it moves to its own
  `zz_` layout.
- `Allow User Abort [ Off ]` keeps a user from leaving a script half-finished with
  Escape.
- **Set Error Capture is not part of the header.** It is turned on only
  immediately before a step whose error is checked, and the check comes right
  after that step (or, for a transaction, right after Commit Transaction):
  - `Set Error Capture [ On ]`, then the step (or the Open Transaction …
    Commit Transaction block), then capture `Get ( LastError )` into a variable as
    the very next step, then `Set Error Capture [ Off ]`.
  - Never leave it on for the rest of a script "to be safe": an error nobody
    checks is an error nobody sees.
  - One exception: a `Go to Record/Request/Page [ Next ; Exit after last ]` loop
    keeps it on through the loop. With it off, the 101 the last record raises makes
    `adk script run` report "Record is missing" instead of the script's result.
  - Scripts that must run on FileMaker Server have no dialogs anyway; error
    capture there is still turned on only around checked steps, so the same
    script behaves the same way on Pro and Server.
- The script ends with an `Exit Script` step returning the result shape from
  "Script results". Earlier `Exit Script` steps are fine wherever the logic wants
  an early return, and each returns the same shape.
- The shape each step takes in a write is the fm CLI's: `filemaker help script
  steps` gives it.

## ExecuteSQL

- **Use a relationship when the graph can express the rule.** A uniqueness check,
  a related count or a read of a parent's child rows goes through a table
  occurrence, so a rename never breaks it and the indexes do the work.
- **Use ExecuteSQL when the graph can't express the rule without a new field**,
  such as ranges combined with a status OR and an existence check, or when there
  is no record context, such as whole-table counts in a setup script.
- In every query, each table and field name comes from `SQL_TableName ( field )`
  or `SQL_FieldName ( field )`, given the field itself. The names then follow a
  rename, and the quotes protect a name that becomes a reserved word:

  ```
  "SELECT COUNT(*) FROM " & SQL_TableName ( Agreement::ID ) & " a WHERE a." &
  SQL_FieldName ( Agreement::ID_Account ) & " = ?"
  ```

- Values go in as `?` parameters, never concatenated into the text.
- A query error returns `"?"`. A script checks for it and fails with its own
  error code. It never compares the result as a number, because `"?"` is not
  zero.

## Card layouts for input

Show Custom Dialog is for messages and yes/no confirmations only. Anything the user
types or picks goes on a card layout, so it can have multi-line boxes, pop-ups,
calendars and concealed edit boxes.

- **Inputs are globals.** Each lives on the table its value ends up in, named after
  the target field plus `_g` (`TicketNote::NoteBody_g`). Fixed choices are pop-ups
  or drop-downs on a value list, never free text.
- **The UI script owns the card.** It:
  1. Does its usual checks, then fills the globals with defaults.
  2. Opens the card with New Window, style card, `closeButton` false, so Cancel or
     the submit button is the only way out.
  3. Goes to the first field, then loops `Pause/Resume Script [ Indefinitely ]`
     until `$$CARD_ACTION` is set.
  4. On submit: commits, copies the globals to variables and calls the core script.
     If the core script refuses, it shows the error in a dialog over the card and
     pauses again, so nothing typed is lost.
  5. On every way out, clears the globals and `$$CARD_*`, then closes the card.
- **Every card button runs `Card - Respond`** with `"submit"` or `"cancel"` and the
  button option Resume (`onError: resume` on the Perform Script action). It only sets
  `$$CARD_ACTION`; the paused UI script does the rest.
- Card text can use `<<$$CARD_TITLE>>`, and hide conditions can test `$$CARD_MODE`
  and `$$CARD_AI_LOG`, which the UI script sets before opening the card.
- Core scripts stay dialog-free and take JSON as before. A card changes only the UI
  script, and a card flow can only be tested in FileMaker Pro, because a paused
  script needs a person.
- A secret (an API key) is typed into a concealed edit box on a global, passed to
  the core script, and the global is cleared straight after, whatever the outcome.

## Navigation and UI actions

No button carries its own Go to Layout, Go to Object or Go to Record step, and no
module or panel gets a script of its own. A few scripts that take parameters do
all of it, and buttons only pass them JSON.

- **`Nav_Modules`** (custom function) is the one map of modules: each key holds
  `{label, layoutId, order, roles}`. It stores **layout ids, not names**, so
  renaming or reordering a layout can't break navigation. An empty `roles` means
  every role. Optional keys:
  - `detailLayoutId`: the module's detail layout, for `"view":"detail"`.
  - `onArrive` and `arriveParam`: a script run by name, with that parameter,
    after the nav bar opens the module. Tickets uses `Ticket - Show List`
    with `{"filter":"open"}`.
- **`Nav_LayoutName ( layoutId )`** turns an id into the layout's current name,
  or `""` if no layout has that id. **`Nav_CanOpen ( module )`** is True when
  the account's privilege set is in the module's `roles`.

| Script | Parameter | Does |
| --- | --- | --- |
| `Nav - Go to Module` | `{"module":"tickets"}`, plus optional `"view":"detail"` and `"keepFoundSet":true` | Core, no dialogs. Looks the module up, checks the role, goes to its list or detail layout, runs `onArrive` unless the view is detail or the found set is kept, and returns the standard result |
| `Nav - Go to Module UI` | same | The only script a nav button runs. Shows one dialog when the core script refuses |
| `Nav - Go to Record UI` | `{"direction":"previous\|next\|first\|last"}` | The record arrows on every detail layout |
| `UI - Show Panel` | `{"panel":"pnlTime"}` | Go to Object by name, then refreshes the window |
| `UI - Refresh` | none | Refresh Window with cached join results flushed. Used by "as of" Refresh buttons |

- **Adding a module** takes one entry in `Nav_Modules` and one nav segment
  passing `{"module":"<key>"}`. It needs no new script.
- **Moving between a list and its detail** goes through the same scripts:
  - A row on a list passes `{"module":"<key>","view":"detail"}`. Go to Layout
    keeps the clicked record current.
  - A detail layout's "back to list" button passes
    `{"module":"<key>","keepFoundSet":true}`, so Previous and Next still walk
    the same set.
  - The nav bar passes the module alone, so the list opens in its default
    state.
- **Every module layout carries the nav bar** in a 44-pt top navigation part,
  with its own module as a fixed active segment. Windows that open on their own
  (Similar Tickets, Similar Articles) and print layouts don't.
- **The nav bar** is a button bar whose segment labels read the map:
  `JSONGetElement ( Nav_Modules ; "<key>.label" )`. A segment can't be hidden
  on its own, so a module limited to some roles is a separate one-segment bar,
  hidden with `not Nav_CanOpen ( "<key>" )`.
- **Panels** are slide panels named `pnl<Key>`, with a tab button bar over them
  whose segments run `UI - Show Panel`. The bar's Active Segment is a
  calculation testing `GetLayoutObjectAttribute ( "pnl<Key>" ; "isFrontPanel" )`.
  That calculation has to be set by hand in Pro, because the CLI can only set a
  fixed active segment.
- **Error codes 5470 to 5489** are reserved for navigation and UI:
  - 5470: the module is unknown.
  - 5471: the module's layout is missing.
  - 5472: no such panel on this layout.
  - 5473: the account's role can't open the module.
  - 5474: the module has no detail view.
  - 5475: a list was given an unknown filter.
  - 5476: a list script was run from a layout that isn't on its table.

## UI theme: Still Water

Layouts are moving to the **Still Water** theme one at a time. So far:
- **Fully restyled:** Ticket Detail, its two cards and Ticket List.
- **Themed but not yet restyled:** every other module layout has the theme and
  the nav bar, with its contents still on the default styles.

Apex Blue stays the file's default until the rest follow.
The guide is `docs/still-water-theme-guide.pdf`.

- **The generator is the source.** `ui/still-water/build_theme.py` writes
  `still-water.css` and the theme update. Change a style there, apply it, then
  diff the stored theme against the CSS. A style the developer saves in Pro is
  copied back into the generator, so the next rebuild keeps it.
- **Style families:**
  - `t-` text: t-title, t-number, t-head, t-big, t-mid, t-body, t-strong,
    t-second, t-read, t-label.
  - `f-` fields: f-edit, f-title, f-read, f-long, f-ro.
  - `p-` pop-ups: p-pill, p-primary.
  - `btn-` buttons: btn-primary, btn-secondary, btn-quiet, btn-danger,
    btn-small, btn-link, btn-icon, row-link (a clear whole-row click target
    that tints on hover).
  - `part-` parts: part-nav for the top navigation part, part-card for the
    body of a card window, part-row for a list's header and rows (white with
    a 1-pt bottom line).
  - Others: pill, initials, notice, ai-banner, meter-step, nav, tabs,
    panel-head, card, well, line, row-internal, row-locked.
- **Record detail layout:** 1440 wide.
  - A 44-pt top navigation part and a 112-pt header.
  - Three columns: 296 (anchored left, top and bottom), 768 (anchored on all
    four sides) and 296 (anchored top, right and bottom).
- **List layout** (Ticket List is the model): 1440 wide, list view, with no
  current-record indicator.
  - A 44-pt top navigation part, then a 148-pt header in part-row:
    - the t-title title, with a live count beside it;
    - the primary action at the right;
    - a `tabs` bar of filters, with the search field to its right;
    - t-label column headings, replaced by one t-second line when nothing is
      found.
  - 44-pt rows in part-row. Every value is read-only text, with status pills and
    a state-coloured deadline.
  - One row-link button covers the whole row, at the front, and opens the
    record's detail view.
  - Filters run the list script, for example `Ticket - Show List
    {"filter":"open"}`. It finds, sorts, sets `$$<TABLE>_FILTER` and returns
    the count. The tabs' Active Segment is a calculation on that global,
    set by hand in Pro.
  - The search field is a global (`Search_g`) with an OnObjectSave trigger
    that runs the list script's `search` filter. An empty search falls back to
    the default filter.
  - A find with no matches shows an empty list, not the old found set.
- **Card windows:**
  - The layout width equals the window width, or the card scrolls.
  - The body part uses part-card, with a 24-pt inner margin.
  - A t-title title, then one t-second line saying what will happen or who
    will read it.
  - Cancel (btn-secondary) and the primary button sit at the bottom right.
- **Portal rows carry no border**, because FileMaker draws it in empty rows too.
  Each row holds a 1-pt `line` rectangle instead, hidden with
  `IsEmpty ( <TO>::ID )`.
- **Read-only twins:** where a role or a record state can't edit a field, a text
  object showing the field's value sits in the same place as the field, with the
  opposite hide formula. Examples are Billing's view and locked (Approved or
  Billed) time and charge rows.
- **Long text in a row** shows as a two-line preview, with its line breaks
  folded into spaces, plus a "Read all" popover holding the full text. A
  popover's contents start below its title bar, about 24 pt down.
- **Money** uses Data Formatting: currency, `$`, two fixed decimals and a
  thousands separator, as on the invoice layouts. A text calculation can't take a
  number format, so it builds the same text itself.
- **Deadlines** show a state icon, a headline and a detail line, an "as of" time
  with a Refresh button (`UI - Refresh`), and ten `meter-step` objects coloured
  by conditional formatting from `SLA_State` and `SLA_StepsUsed`.
- **Fonts:** Segoe UI and Segoe UI Semibold, through `-fm-font-family`. The Mac
  fallback (SF Pro Text, then Helvetica Neue) hasn't been checked on a Mac.
- **Icons:** a button's icon is stored in the file's image library, so the layout
  needs no icon files. The first set of hand-drawn SVGs didn't render properly in
  FileMaker and isn't kept in the repository. The developer is replacing the icons
  with FileMaker-compatible ones.
