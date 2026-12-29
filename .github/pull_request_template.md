Closes #

## What changed

<!-- Tables, fields, relationships, value lists, scripts, layouts and privilege sets created or changed in the FileMaker file, plus any project files. -->

## Tests

<!-- One row per test from the issue / BUILD_BRIEF.md. -->

| Test | Expected | Actual | Pass |
| --- | --- | --- | --- |
|  |  |  |  |

## Manual steps

<!-- Anything done by hand in FileMaker Pro because the kit cannot do it, with exact steps. "None" if none. -->

## Checklist

- [ ] Timestamped backup of the .fmp12 taken before the changes
- [ ] Dry run passed before the real run
- [ ] Every change read back, every calculation checked (none stored as quoted text)
- [ ] Names follow `.adk/standards` (and the ADK baseline where those are silent)
- [ ] No passwords, API keys or real client data in the diff
- [ ] Save a Copy as XML into `xml/` and included in this PR
- [ ] Dated entry added to `DECISIONS.md`
