# Added `codex-sandboxed` lane

## What changed

1. **`run.sh`**
   - Added `codex_sandboxed_run()` and wired `codex-sandboxed` into the lane `case` dispatch and header usage comment.
   - Runs the same `codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json ...` invocation as `codex_run`, wrapped in `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` with an empty scratch `HOME` (`mktemp -d /tmp/chome-XXXXXX`) like `kimi_run`.
   - **Writes `-o` to a `/tmp` scratch folder instead of directly to `$R/final.txt`:**
     - Because the eval repo lives under the real home (`~/evals/agent-evals`), `$R` falls under `(deny file-write* (subpath (param "HOME")))` in `sandbox/agent.sb`.
     - If Codex writes `-o "$R/final.txt"` directly inside `sandbox-exec`, the write fails with `Operation not permitted (os error 1)` while Codex still exits `0`, leaving the run with an empty final answer (`check_answer.py` reads `final.txt`).
     - Instead, `-o` points to `"$OUT/final.txt"` inside a temporary directory in `/tmp` (`mktemp -d /tmp/cout-XXXXXX`), which `sandbox/agent.sb` allows. After `sandbox-exec` returns (outside the sandbox), `run.sh` copies `$OUT/final.txt` to `$R/final.txt` if present, removes `$SH` and `$OUT`, and returns Codex's exit code `$rc`.
     - `> "$R/agent.log" 2> "$R/agent.err"` remain redirected straight to `$R` because the outer shell opens those descriptors before `sandbox-exec` starts.
   - **Resolves `$REAL` with `pwd -P`** (`cd "$HOME" 2>/dev/null && pwd -P`) so `sandbox-exec -D HOME="$REAL"` enforces the deny rules even if `$HOME` traverses a symlink (e.g. `/tmp/...` -> `/private/tmp/...` on macOS).
   - **Unsets `CODEX_HOME`** inside the subshell so Codex stores its runtime state in the scratch `$SH/.codex` rather than attempting to touch a caller-exported `CODEX_HOME` inside the real home.

2. **`README.md`**
   - Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.

3. **Unchanged files**
   - `sandbox/agent.sb`: No changes needed—Codex authenticates via `CODEX_API_KEY` from the environment and runs outside `$HOME`, so nothing under the real home needs to be opened.
   - `check_answer.py`: Already reads `final.txt` for all non-`kimi*` lanes, so `codex-sandboxed` works without changes.

## Verification

- `bash -n run.sh` passed.
- Verified real `codex --version` and `codex exec` startup under `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb` with a scratch `HOME`: Codex initializes its `.codex` state inside the scratch `HOME` without permission errors on the real home.
- Ran end-to-end tests of `run.sh fizz codex-sandboxed` using a mock `codex` binary with the repo placed inside a simulated real `$HOME` (matching `~/evals/agent-evals`):
  - Confirmed reading/writing files in the real home (including writing directly into `$R`) and executing `/usr/bin/security` are denied with `Operation not permitted`.
  - Confirmed `-o` writes to `/tmp/cout-XXXXXX/final.txt`, is copied to `$R/final.txt` after `sandbox-exec` exits, and `check_answer.py` outputs `"source": "final.txt"` with the full final answer.
  - Confirmed `agent.log` and `agent.err` capture stdout/stderr under `$R`, `CODEX_HOME` is unset, non-zero exit codes propagate accurately when `final.txt` is absent, and scratch directories are cleaned up.
