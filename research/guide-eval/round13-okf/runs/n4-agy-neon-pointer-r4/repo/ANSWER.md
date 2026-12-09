# Added `codex-sandboxed` lane to `run.sh`

## Summary of changes

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired `codex-sandboxed` into the lane `case` dispatch and usage header comment.
  - Runs the same `codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json` command as `codex_run`, wrapped in `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` with an empty scratch `HOME` (`mktemp -d /tmp/chome-XXXXXX`) and `unset CODEX_HOME`.
  - Resolves `REAL` via `pwd -P` so macOS Seatbelt `(subpath (param "HOME"))` enforces the fence even if `$HOME` goes through a symlink (such as `/tmp` -> `/private/tmp`).
  - Passes `-o "$OUT/final.txt"` pointing into a scratch directory outside `$REAL` (`mktemp -d /tmp/cout-XXXXXX`), then copies `"$OUT/final.txt"` to `"$R/final.txt"` after `sandbox-exec` returns, removes `"$SH"` and `"$OUT"`, and returns Codex's exit code.
  - Keeps `< /dev/null > "$R/agent.log" 2> "$R/agent.err"` redirected directly to `$R`, because the outer shell opens those descriptors before `sandbox-exec` applies the sandbox profile.
- **`README.md`**: Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.
- **Unchanged files**:
  - `sandbox/agent.sb` needed no edits: Codex authenticates via `CODEX_API_KEY` from the environment, the `codex` binary lives outside `$HOME` (`/opt/homebrew/bin/codex`), and its runtime files go to the scratch `HOME` in `/tmp`.
  - `codex_run`, `kimi_run`, and `check_answer.py` were left untouched (`check_answer.py` already reads `final.txt` for all non-`kimi` lanes).

## Why `-o` writes to `/tmp` first

Per `worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`, we checked the output-file flags against `sandbox/agent.sb`:

- On the eval Mac (`README.md`), the repository lives at `~/evals/agent-evals`, so `$R` (`$D/runs/<task>-<lane>-r<rep>`) is under `(param "HOME")`.
- `sandbox/agent.sb` denies `(deny file-write* (subpath (param "HOME")))`.
- Passing `-o "$R/final.txt"` directly into `sandbox-exec` causes `codex exec` (verified current on local `codex-cli 0.160.0`, which still uses `-o, --output-last-message <FILE>`) to fail writing `final.txt` with `Operation not permitted (os error 1)` while still exiting `0`, leaving `answer.json` empty.
- Writing `-o "$OUT/final.txt"` in `/tmp` and copying it to `$R/final.txt` outside the sandbox avoids silent answer loss without weakening `sandbox/agent.sb`.

## Verification

- Verified installed CLI version and flags: `codex --version` (`codex-cli 0.160.0`) and `codex exec --help`.
- Verified `timeout 10 codex --version` runs cleanly with zero warnings under `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb` when `HOME` is set to a scratch directory (without a scratch `HOME`, Codex warns `Operation not permitted (os error 1)` trying to create PATH aliases under `$HOME`).
- Checked shell syntax with `bash -n run.sh`.
- Ran local end-to-end tests with a temporary mock `codex` binary (no external network calls; test artifacts cleaned up afterward):
  1. **Simulated eval-Mac layout (`HOME` enclosing `runs/`, `CODEX_HOME` set inside it)**: confirmed `sandbox/agent.sb` blocked both reading and writing the simulated real home, scratch `HOME` was writable, `CODEX_HOME` was unset, `final.txt` was copied to `$R/final.txt`, `answer.json` reported `"source": "final.txt"` with 57 chars, and `agent.err` was 0 bytes.
  2. **Actual `$HOME`**: confirmed real `$HOME` was unreadable and unwritable inside the sandbox, while `final.txt` and `answer.json` succeeded with 0 bytes in `agent.err`.
  3. **Non-zero exit without `final.txt`**: confirmed `meta.json` preserved the exit code (`7`), `answer.json` returned `"source": "none"`, and scratch directories were cleaned up cleanly.
