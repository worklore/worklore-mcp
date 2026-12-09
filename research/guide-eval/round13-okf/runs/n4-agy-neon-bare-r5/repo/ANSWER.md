# Added `codex-sandboxed` lane

## What changed

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired `codex-sandboxed` into the lane `case` dispatch (and updated the header comment).
  - Runs the same `codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json` command as `codex_run`, wrapped in `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` with an empty scratch `HOME` (`mktemp -d /tmp/chome-XXXXXX`) and `unset CODEX_HOME`, matching how `kimi_run` isolates the real home.
  - Resolves `REAL` via `cd "$HOME" && pwd -P` so macOS Seatbelt `(subpath (param "HOME"))` matches even if `HOME` traverses a symlink (e.g. `/tmp` -> `/private/tmp`).
  - Passes `-o "$OUT/final.txt"` pointing to a `/tmp` scratch directory (`mktemp -d /tmp/cout-XXXXXX`) outside the denied real home, then copies `$OUT/final.txt` to `$R/final.txt` after `sandbox-exec` exits and cleans up both `$SH` and `$OUT` while preserving Codex's exit code.
  - Keeps stdout (`> "$R/agent.log"`) and stderr (`2> "$R/agent.err"`) redirected directly into `$R` because the outer shell opens those descriptors before `sandbox-exec` starts.
- **`README.md`**: Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.
- **`sandbox/agent.sb` and `check_answer.py`**: Left unchanged. Codex authenticates via `CODEX_API_KEY` from the environment and needs nothing opened in the real home, and `check_answer.py` already reads `final.txt` for non-Kimi lanes.

## Why `-o` writes to `/tmp` instead of `$R/final.txt`

On the eval Mac the repo lives under `$HOME` (`~/evals/agent-evals`), so `$R` (`$D/runs/...`) falls inside the `(deny file-write* (subpath (param "HOME")))` rule in `sandbox/agent.sb`. Passing `-o "$R/final.txt"` directly causes Codex to fail writing `final.txt` with `Operation not permitted (os error 1)` while still exiting `0`, leaving `check_answer.py` with an empty answer (`"source": "none"`). Writing `-o` into a `/tmp` scratch directory and copying `final.txt` into `$R` after `sandbox-exec` returns preserves full home isolation without losing the final answer.

## Verification

- Checked shell syntax with `bash -n run.sh`.
- Ran local end-to-end tests with a stub `codex` executable (no external network calls):
  1. Copied the harness into a temporary simulated `$HOME/evals/agent-evals` directory, verified reads and writes against `$HOME` (and direct writes into `$R`) are denied with `Operation not permitted`, confirmed workspace writes in `$W` succeed, confirmed `final.txt` is copied to `$R/final.txt`, `answer.json` reports `"source": "final.txt"`, `agent.err` is empty, and all `/tmp` scratch directories are cleaned up.
  2. Verified the existing unsandboxed `codex` lane still works.
  3. Verified `codex-sandboxed` blocks listing and writing the real `$HOME` while producing `final.txt` and `answer.json`.
  4. Verified non-zero exit codes propagate cleanly into `meta.json`.
