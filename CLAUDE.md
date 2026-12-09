# Which model does which job

The main chat runs on Sonnet (set in `.claude/settings.json`, or `/model sonnet`). It does the building: writing and editing code.

- Searching, reading files, running tests and simple mechanical edits go to `scout` (Haiku).
- A bug that is still there after one attempt, or a risky change to login, payments or the database, goes to `fixer` (Opus).
- Planning a big feature, or reviewing logins, payments and user data, goes to `planner` (Opus, read-only).

Rules:
- Small, clear tasks stay in the main chat. Do not call `planner` or `fixer` for them.
- Use `scout` whenever a job is mostly searching, reading or running something.
- Never move the main chat to a bigger model yourself. If a task is too hard, hand that part to `fixer` or `planner`.
