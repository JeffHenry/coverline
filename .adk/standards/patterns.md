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
