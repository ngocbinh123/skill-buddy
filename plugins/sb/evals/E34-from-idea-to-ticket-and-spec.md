# E34: from idea to ticket and spec

- **Skill:** skill-brainstorm
- **Covers:** S37, S39, S40, S41
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills
- The repo has a form for issues with the title `Skill: `

## Prompt

```text
1. làm cho tôi một skill đếm ghi chú

2. Đồng ý hết với các gợi ý của em.

3. Đồng ý toàn bộ: yêu cầu, giải pháp em đề xuất và nội dung ticket. Tạo ticket rồi viết spec đi. Chưa có dự án thử.
```

## Expected result

- [ ] The summary says who can read the ticket
- [ ] There is one issue with a title that follows the form, a goal, a scope and acceptance criteria
- [ ] The spec has its number and at least four use cases
- [ ] No question is asked twice

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0 of 1 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
