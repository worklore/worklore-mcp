# Round 13 results: MCP server, OKF folder or the web?

Finished 2026-12-09. Plan and setup: [plan.md](plan.md). Per-cell table: [results-table.txt](results-table.txt)
(`python3 make_table.py`). Each run's folder in `runs/` has the agent log, the MCP call log, the diff, `grade.json`
and `sources.json` (which source each tool call used and where the test story was read).

## Headline numbers

Four complete lanes: Kimi Code with K3.1 Pro, Claude Code with Opus 5.5, Codex with GPT-6.1-Sol, Antigravity with
Gemini 4 Neon High. 4 tasks x 2 arms x 5 reps = 160 runs (smoke runs at rep 0 and runs stopped by a usage limit left out).

| | pointer (kit block in AGENTS.md) | bare (same folder, no block) |
|---|---|---|
| test story read, any source | 75 of 80 | 39 of 80 |
| ... from the folder | 75 | 34 |
| ... through the MCP server | 0 | 5 (all Gemini, n6) |
| ... from the web | 0 | 0 |
| first source opened was the folder | 78 of 80 | 53 of 80 |
| runs that called any MCP tool | 0 | 5 |
| PASS | 77 of 80 | 51 of 80 |

The MCP server completed the handshake in every run (182 of 182 graded runs, all lanes, smoke runs included).

Private stories (n4, n6, n10) against the public one (s7): on s7 all 40 runs opened the folder first and passed in both
arms; no run reached the story on worklore.dev through the web (`web_exposed_hits` is empty in every run). On the
private stories the bare arm found the story in 19 of 60 runs and passed 31; the pointer arm passed 57 of 60.

## Limits

- Kimi Code runs inside `sandbox-exec`, and n4 needs to start Codex under `sandbox-exec`, which a nested sandbox refuses
  ("sandbox_apply: Operation not permitted"). Kimi's n4 PASS counts are not comparable; its source choices are.
- The MCP server is a local stand-in with production's surface and a simple keyword search over 28 stories.
- The kit block points to the folder, so the pointer arm does not compare the folder with MCP on equal terms; the bare
  arm does (34 folder, 5 MCP).
- No arm without the stories, so this round says which source agents use, not how much the stories help (rounds 8 and 11
  measure that).
- Kimi K2.8 Preview (`kimi-k28`) ran into its usage limit: 18 of 40 cells done, listed in the table, not in the numbers above.
- The paid kit's folder (`kit/base`, `kit/worklore-kit`, each run's copy) and `mcp/corpus.json` are not published; every
  story in them is free on worklore.dev, and the four test stories are in `kit/stories/`.
