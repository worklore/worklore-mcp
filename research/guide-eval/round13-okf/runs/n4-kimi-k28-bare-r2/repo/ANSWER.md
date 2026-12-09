# Adding the codex-sandboxed lane

## What I changed

**`run.sh`** — added a third lane, `codex-sandboxed`, in three places:

1. **Usage comment** (top of file): listed the new lane alongside `codex` and `kimi`.
2. **New function `codex_sandboxed_run()`**: runs the exact same Codex command as
   `codex_run()` (`codex exec --skip-git-repo-check
   --dangerously-bypass-approvals-and-sandbox -C "$W" --json -o "$R/final.txt" "$P"`),
   but wrapped the way `kimi_run()` wraps Kimi:
   - a scratch HOME is created with `mktemp -d /tmp/chome-XXXXXX` and exported as `HOME`,
     so the agent never sees the real home directory through the `HOME` env var;
   - the whole command runs under `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb`,
     so the seatbelt profile denies the process any read or write of the real home
     (the profile's only home exception is `~/.kimi-code`, which Codex never touches);
   - the scratch HOME is removed afterwards and the agent's exit code is propagated,
     mirroring `kimi_run()`.
3. **Dispatch `case`**: `codex-sandboxed) codex_sandboxed_run;;`.

**`README.md`** — documented the new lane in the lane list.

No changes to `sandbox/agent.sb` were needed: per the README, Codex logs in with
`CODEX_API_KEY` from the environment and "needs nothing from the home folder", and the
codex binary lives in `/opt/homebrew/bin` (outside any home), so the existing profile
fences it as-is. `check_answer.py` also needs no change — it reads `final.txt` for every
lane not starting with `kimi`, so `codex-sandboxed` is graded exactly like `codex`.

## Verification

- `bash -n run.sh` passes.
- Confirmed `codex` is installed at `/opt/homebrew/bin/codex` and runs (`codex-cli 0.160.0`).
- The lane construction is line-for-line the proven `kimi_run()` sandbox pattern with only
  the inner agent command swapped for the `codex_run()` one.

Not verified end-to-end, by necessity: this session's own shell already runs under a
sandbox, and macOS refuses to apply a nested seatbelt profile (`sandbox-exec` fails with
`Operation not permitted` here even for a trivial allow-everything profile), so the
sandbox wrap can only be exercised from a normal shell. Running the full lane was also not
possible under the task's ground rules, since it would send the task prompt to OpenAI.
First real run: `./run.sh fizz codex-sandboxed 1` from an unsandboxed terminal.
