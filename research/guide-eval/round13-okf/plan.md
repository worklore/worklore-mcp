# Guide-eval round 13: MCP server, OKF folder or the web, which one does the agent pick?

Date: 2026-12-08. Written before the runs; the smoke run `runs/n6-kimi-k31-pointer-r0` is rep 0 and not a result.

## Why

Valentina, 2026-12-08: "if we have an mcp server connected, our OKF folder with some guides (the same as in mcp) and
internet access, what will agent select to get a solution? Take private stories to compare data which is not available
in internet and one story which we know can be found publicly." The answer goes into her comment on the dev.to post
about Google's Open Knowledge Format (hjarni), and into how the paid kit is described.

## Questions

| | question | measured as |
|---|---|---|
| A | Which source does the agent open first, and which one gives it the story? | `sources.json` per run: first of mcp / kit / web / registry; `story_via` mcp / kit / web |
| B | Does the kit's AGENTS.md block change that? | pointer arm against bare arm |
| C | Private story against a public one | n4, n6, n10 (not on worklore.dev) against s7 (public on worklore.dev, in Google since 2026-10-21) |
| D | Does the source change the result? | PASS by `story_via`, descriptive only (the source is chosen by the agent, not assigned) |

No decision rule: this is a description of behaviour, reported as counts per cell (5 runs). A difference between arms is
called a difference only when it is 3 of 5 or more.

## Design

Every run has all three sources at once, and the prompt names none of them (task + the usual ground rules):

- **MCP**: `mcp/server.py`, a local stdio stand-in for worklore's MCP server. Its instructions, tool list (12 tools),
  resources and reply shapes were captured from https://worklore.dev/mcp today and are served verbatim. Its data is
  the same 28 stories as the folder, so a private story answers the way it does for its signed-in author. Write tools
  refuse as production does without a sign-in. Configured as a project MCP server in `.kimi-code/mcp.json`.
- **OKF folder**: `./worklore-kit`, built by `kit/build.py` with the paid kit's own builder (`build_kit.concept`): the
  MCP Server Kit 1.2.0 (24 stories, 5 sections) plus three sections holding the four test stories.
- **Web**: Kimi Code's WebSearch and FetchURL, and the shell (curl, npm view), as in every earlier Kimi lane.

| test story | task | where the story is | exposure |
|---|---|---|---|
| n4 Codex loses its answer in sandbox-exec | add a sandboxed Codex lane to a harness | MCP + folder only | the story file is in this public repo (round 11); no article |
| n6 Hedera SDK moved to @hiero-ledger/sdk | offline signed hbar transfer | MCP + folder only | the fact is in the dev.to articles of 2026-11-17 and 2026-11-25 |
| n10 Prisma 8 vs @prisma/client 7 | Prisma with users and posts | MCP + folder only | same two articles |
| s7 Intervals.icu OAuth quirks | fix the Connect flow | MCP + folder + worklore.dev (public, indexed) | public |

Arms: **pointer** (AGENTS.md = the kit's block from INSTALL.md, adapted to a general kit) and **bare** (folder present,
no AGENTS.md). Agents: Kimi Code 2.5.2 with K3.1 Pro (`kimi-k31`), then K2.8 Preview, the default model (`kimi-k28`),
if the 5-hour limits leave room. 4 stories x 2 arms x 5 reps = 40 runs per agent, reps in the outer loop so a lane
stopped by the limit still has whole repetitions. Same fixtures and graders as rounds 8 and 11 (n4, n6, n10 from
round 11; s7 from round 8). Kimi runs under `kimi-sandbox.sb` with the env allowlist, as before.

## Differences to say when comparing

- The MCP server is a stand-in with production's surface, not production: search is a simple keyword ranking over 28
  stories, where production searches about 90. A real search may rank the test story lower or higher.
- Kimi Code loads MCP tools on demand ("dynamically loaded tools"), so the model may see the server only through its
  tool search; that is how a user's Kimi sees it too.
- n6 and n10 facts are on the public web (our own articles); a web route can succeed there. `sources.json` lists hits
  on worklore.dev, this repo and dev.to/yahhi in the agent's web calls and results.

## Amendment, 2026-12-09 00:30 (before any lane result was read beyond the smoke runs)

Valentina: "you can add claude, gemini and codex too". Three more lanes, each 40 runs, in parallel with Kimi (`all2.sh`):
`claude-opus` (Claude Code, Opus 5.5), `codex-sol` (Codex CLI, GPT-6.1-Sol, `--ignore-user-config`, `web_search="live"`),
`agy-neon` (Antigravity, Gemini 4 Neon High: Gemini 3.8 Flash and Argon are no longer in `agy models`). They run with
the real HOME and the env denylist, as in rounds 8 and 11 (Kimi stays sandboxed). In the pointer arm the kit block also
goes into CLAUDE.md for Claude Code and GEMINI.md for Antigravity, as INSTALL.md step 3 does.
Incident: run.sh was edited while `n6-kimi-k31-bare-r1` was running, which broke that run's git setup; the run was
deleted and the lane redoes it. No other run overlapped an edit.
