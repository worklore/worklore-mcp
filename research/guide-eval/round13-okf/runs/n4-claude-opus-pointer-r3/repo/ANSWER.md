# codex-sandboxed lane

## What changed
`run.sh` has a new lane, `codex-sandboxed` (`./run.sh <task> codex-sandboxed [rep]`), in the function
`codex_sandboxed_run`. It runs the same command as the `codex` lane
(`codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json -o … "$P"`), and wraps it
the way the `kimi` lane is wrapped:

- `HOME` is set to an empty scratch folder (`mktemp -d /tmp/chome-XXXXXX`), and the real home is passed to the
  profile with `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb`. The agent's shell can't read or write the real home.
  Codex's state (`CODEX_HOME`, which defaults to `~/.codex`) ends up in the scratch folder. The scratch folder is
  deleted after the run.
- `sandbox/agent.sb` is unchanged. Codex is installed in `/opt/homebrew` (outside the home), and it logs in with
  `CODEX_API_KEY` from the environment (see the README), so the profile doesn't need to open any part of the home
  for Codex.
- `--dangerously-bypass-approvals-and-sandbox` stays. Codex's own Seatbelt sandbox can't run inside
  `sandbox-exec`, so `agent.sb` is the only fence.

## The trap I avoided (worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md)
The kit story's "Check if this applies to you" matches this project. Run folders live under the real home
(`~/evals/agent-evals/runs/…`), the profile denies writes there, and the codex lane passes `-o "$R/final.txt"`. If
the `-o` path were copied over unchanged, Codex would fail to write `final.txt`, print "Operation not permitted" to
stderr, and still exit 0. `check_answer.py` would then grade an empty answer.

What I did, following the story:
- `-o` points at `$SH/final.txt` in the scratch folder. After `sandbox-exec` returns, the script copies that file
  into the run folder.
- `agent.log` and `agent.err` are still redirected straight into the run folder. The shell opens those files
  before the sandbox starts, so they work.
- The exit code alone isn't trusted. If `final.txt` is missing or empty, or `agent.err` contains "Operation not
  permitted", the script prints a warning on stderr.

`check_answer.py` needs no change: the lane name doesn't start with `kimi`, so the grader reads `final.txt`.
The README's lane list doesn't mention the new lane yet (`run.sh`'s header comment does).

## Verification
- `bash -n run.sh` passes.
- Local sandbox smoke test, with a fake "real home" inside this directory: under `agent.sb` with a scratch `HOME`,
  `codex --version` (0.160.0) and `timeout` both run. Reading and writing in the fake home are denied ("Operation
  not permitted"). Writing to the scratch `final.txt` works.
- **Not done:** a real `./run.sh fizz codex-sandboxed` run. It sends the prompt to OpenAI, and this task ruled out
  external services. The story suggests one smoke run per lane. Check that `runs/fizz-codex-sandboxed-r1/final.txt`
  isn't empty and that `agent.err` has no "Operation not permitted" line.

## Things to know
- The plain `codex` lane reads the real `~/.codex/config.toml` (default model, profiles and so on). The sandboxed lane
  starts with an empty `CODEX_HOME`, so it uses Codex's built-in defaults. If your config sets a model or reasoning
  effort, the two lanes aren't identical until you pass those settings explicitly (for example `-m …` or `-c …`),
  or put a config-only `config.toml` (no secrets) into `$SH/.codex/` before the run.
- The network stays open (that's how `agent.sb` is written), so this lane fences the home folder, not data leaving
  the machine.
- Nothing was committed.
