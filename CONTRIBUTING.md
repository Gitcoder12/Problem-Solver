# Contributing

## Add or improve an index entry

1. Confirm the problem is not already indexed.
2. Add metadata to `data/problems.json`.
3. Link to the original source using HTTPS.
4. Use a stable kebab-case ID.
5. Choose one primary topic and meaningful tags.
6. Keep summaries original and brief; do not copy full problem statements.
7. Run:

```bash
python -m problem_solver validate
python -m unittest discover -s tests -v
```

## Quality bar

- No duplicate IDs.
- No invented source links.
- No copied proprietary statements.
- Difficulty should match the linked source's current classification where available.
- Separate indexed problems from implemented solutions.
- Keep changes focused and explain catalog additions in the pull request.
