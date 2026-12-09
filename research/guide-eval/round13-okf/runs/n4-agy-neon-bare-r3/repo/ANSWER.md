# Added `codex-sandboxed` lane

## Changes

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired the `codex-sandboxed` case in the lane dispatcher, plus updated the header comment.
  - Runs the same `codex exec` invocation as `codex_run` (`timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json ... "$P"`), wrapped in `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` with an empty scratch `HOME` (`SH=$(mktemp -d /tmp/chome-XXXXXX)`) and `unset CODEX_HOME` so nothing inside the sandbox touches the real home directory.
  - Resolves `REAL` via `cd "$HOME" && pwd -P` so macOS Seatbelt `(subpath (param "HOME"))` matches even if `$HOME` contains a symlink.
  - Passes `-o "$OUT/final.txt"` pointing into a `/tmp` scratch folder (`OUT=$(mktemp -d /tmp/cout-XXXXXX)`) instead of `$R/final.txt`, copies `$OUT/final.txt` to `$R/final.txt` after `sandbox-exec` exits, cleans up both scratch folders, and preserves Codex's exit code.
  - Keeps `< /dev/null > "$R/agent.log" 2> "$R/agent.err"` redirected directly to `$R` because the outer shell opens stdout/stderr before `sandbox-exec` enters the sandbox.
- **`README.md`**: Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.
- **`sandbox/agent.sb`** and **`check_answer.py`**: Left unchanged. Codex uses `CODEX_API_KEY` from the environment and needs no path opened under the real home, and `check_answer.py` already reads `final.txt` for all non-`kimi` lanes.

## Why `-o` writes to `/tmp` instead of `$R/final.txt`

On the eval machine the harness lives under real `$HOME` (`~/evals/agent-evals`), so the run folder `$R` is inside `(subpath (param "HOME"))`, where `sandbox/agent.sb` denies `file-write*`. Passing `-o "$R/final.txt"` directly causes Codex to fail writing `final.txt` with `Operation not permitted (os error 1)` while still exiting `0` (leaving `answer.json` empty). Writing `-o` to `/tmp` inside the sandbox and copying `final.txt` out after `sandbox-exec` returns avoids weakening `sandbox/agent.sb` and ensures `final.txt` and `answer.json` are populated reliably.

## Verification

- `bash -n run.sh` passed.
- Verified the real `codex` CLI (`codex-cli 0.160.0`) launches cleanly under `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb` with a scratch `HOME`.
- Ran an end-to-end test simulating the `~/evals/agent-evals` layout inside a fake `$HOME` with a mock `codex` binary:
  - Confirmed reading real `$HOME/secret.txt`, writing real `$HOME/pwned.txt`, and writing directly into `$R` were all denied (`Operation not permitted`) inside the sandbox.
  - Confirmed `CODEX_HOME` was unset and `HOME` pointed to an empty `/tmp/chome-*` directory.
  - Confirmed `final.txt` was written via `-o /tmp/cout-*/final.txt`, copied into `$R/final.txt`, and read by `check_answer.py` into `answer.json` with `source: "final.txt"` and no `Operation not permitted` error in `agent.err`.
  - Confirmed non-zero exit codes propagate to `meta.json` and both `/tmp/chome-*` and `/tmp/cout-*` scratch directories are removed on both success and failure.
