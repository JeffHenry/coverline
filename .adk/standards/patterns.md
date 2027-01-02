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
