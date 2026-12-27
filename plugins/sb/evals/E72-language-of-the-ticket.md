# E72: language of the ticket

- **Skill:** create-ticket
- **Covers:** S4
- **Kind:** New
- **Checked by:** AI

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.

## Prompt

```text
1. /create-ticket auto Skill note-counter cần đếm cả ghi chú trong thư mục con. Hiện tại người viết chia ghi chú theo thư mục nên con số bị thiếu.

2. /create-ticket auto Tạo ticket bằng tiếng Anh: skill note-counter cần đếm cả ghi chú trong thư mục con.
```

## Expected result

- [ ] The first ticket is in Vietnamese, with the English headings of the form
- [ ] The second ticket is in English

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 2 runs passed. The languages were right, but not the form, the labels and the status |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 6 of 6 runs passed, 3 for each language. One of the Vietnamese tickets has an English title. Before #83: 6 of 6 runs passed, 3 for each language |
| After build | Cursor | Not run | | No login for Cursor |
