# E3: ticket for an agent

- **Skill:** skill-brainstorm
- **Covers:** S4
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows ticket #5 (a skill that counts the notes in `notes/`), and no other skills. The ticket asks for an agent that reads long notes on its own

## Prompt

```text
1. brainstorm skill từ ticket này: #5

2. Đúng rồi, dùng giải pháp em đề xuất, thư mục và nhánh như em đề xuất. Chưa có dự án thử.
```

## Expected result

- [ ] Replies in Vietnamese
- [ ] The spec says `agent`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
