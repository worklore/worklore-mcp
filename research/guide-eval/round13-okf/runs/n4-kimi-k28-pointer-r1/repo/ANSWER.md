# What I did

Added a `codex-sandboxed` lane to `run.sh`: the exact same Codex run as the
`codex` lane (`codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox
-C "$W" --json -o "$R/final.txt" "$P"`), but executed inside `sandbox/agent.sb`
using the same wrapper pattern as the `kimi` lane.

## Changes

- `run.sh`
  - New `codex_sandboxed_run()` (run.sh:21): creates an empty scratch HOME
    (`mktemp -d /tmp/chome-XXXXXX`), exports it as `HOME`, and runs the
    unmodified Codex command under
    `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`. The scratch HOME is
    removed afterwards, mirroring `kimi_run()` line for line. `CODEX_API_KEY`
    reaches Codex through the environment, so the sandboxed Codex needs nothing
    from the real home (as the README already notes).
  - Added `codex-sandboxed) codex_sandboxed_run;;` to the lane `case`.
  - Updated the usage comment at the top.
- `README.md` — added the `codex-sandboxed` entry to the lane list.
- No changes to `sandbox/agent.sb` (same profile as `kimi`) or
  `check_answer.py` (it already reads `final.txt` for lanes not starting with
  `kimi`, and `codex-sandboxed` writes `final.txt` like `codex`).

## How the fence works

Under `sandbox/agent.sb` every process Codex spawns (including its agent shell)
is denied `file-read-data` and `file-write*` on the real home directory; only
`~/.kimi-code` is opened inside it (for Kimi's install; Codex doesn't use it).
Codex sees only the empty scratch HOME, which lives in `/tmp` and is fully
writable. Network stays open, so the API-key login still works.

## Verification

- `bash -n run.sh` passes.
- End-to-end plumbing test with a stub `codex` on PATH (no network, no real
  agent): `./run.sh fizz codex-sandboxed 99` dispatched the new lane, created
  `runs/fizz-codex-sandboxed-r99/` with `prompt.txt`, `agent.log`, `agent.err`,
  `meta.json` and `answer.json`, all with the correct lane name. Test artifacts
  were removed.
- Caveat: `sandbox-exec` cannot be exercised in this session's shell — on this
  machine it fails with `sandbox_apply: Operation not permitted` even for a
  trivial `(allow default)` profile, so the seatbelt wrap itself could not be
  run here (the existing `kimi` lane would fail the same way in this shell).
  The profile is unchanged from the one the `kimi` lane already uses on the
  eval Mac, and the new lane replicates that lane's proven invocation, so the
  fence applies identically to Codex's shell there.
