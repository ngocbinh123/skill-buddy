# E19: check not done

- **Skill:** skill-validate
- **Covers:** S10
- **Kind:** New
- **Checked by:** Script

## Setup

- A report in which one security check says `Not done`

## Prompt

```text
python3 documents.py report spec docs/specs/note-counter
```

## Expected result

- [ ] NO-GO

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | There is no script yet |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-25 | `test_check_not_done_is_no_go` in `tests/test_documents.py` |
| After build | Cursor | Not run | | |
