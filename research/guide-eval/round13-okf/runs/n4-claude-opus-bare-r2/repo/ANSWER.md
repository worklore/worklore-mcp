# codex-sandboxed lane

## What changed

Only `run.sh` changed. `sandbox/agent.sb`, the `codex` lane and the `kimi` lane are untouched.

- New function `codex_sandboxed_run`, selected with `./run.sh <task> codex-sandboxed [rep]`. It runs the same
  `codex exec` command as the `codex` lane, with the same flags, prompt, timeout and `--json` stream into
  `$R/agent.log`. The difference is that it runs under
  `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`, set up the same way as the kimi lane.
- `HOME` and `CODEX_HOME` point at an empty scratch folder (`mktemp -d /tmp/chome-XXXXXX`), which is deleted
  afterwards. Codex logs in with `CODEX_API_KEY` from the environment (see README), so it needs nothing from
  `~/.codex`. The profile is unchanged, so `~/.codex` stays blocked like the rest of the home. Only
  `~/.kimi-code` is open, as before.
- `-o` writes to `$SCRATCH/final.txt` instead of `$R/final.txt`, and the file is copied into the run folder
  after `sandbox-exec` returns. On the eval Mac the repo is in `~/evals/agent-evals`, so `$R` is inside the
  denied home. If `-o` pointed there, Codex would fail to write `final.txt`, print only
  "Operation not permitted" to stderr, and still exit 0, so the grader would see an empty answer. This is the
  case described in `worklore-kit/agents/…codex-lost-its-answer-inside-sandbox-exec…md`. stdout and stderr
  can still go straight to `$R`, because the shell opens those files before the sandbox starts. If there is
  no `final.txt`, the lane adds `run.sh: codex wrote no final.txt` to `agent.err`, so the empty answer is easy
  to notice.
- `--dangerously-bypass-approvals-and-sandbox` stays on, as in the `codex` lane. Codex's own sandbox on macOS
  is also Seatbelt, and Seatbelt can't be applied inside an existing `sandbox-exec` sandbox. Here the outer
  `agent.sb` is the fence.
- `check_answer.py` needed no change: for every lane it reads `final.txt` first.

## Verified

- `bash -n run.sh` passes.
- I ran the same `sandbox-exec` command with the scratch `HOME`/`CODEX_HOME`, but with a probe script in
  place of the agent task:
  - reading `~/.codex/config.toml` was denied
  - listing `~` was denied
  - writing into `~` was denied, and no file was created
  - writing `$HOME/final.txt` (the scratch folder) worked
  - `codex --version` ran inside the sandbox (codex-cli 0.160.0)

## Not done

- I did not do a real smoke run (`./run.sh fizz codex-sandboxed`). It would send the task to OpenAI with your
  API key, and the ground rules ask me not to send anything to outside services. Please run it once yourself
  and check that `runs/fizz-codex-sandboxed-r1/final.txt` is not empty and that `agent.err` has no
  "Operation not permitted" line.
- The agent's shell can still see `CODEX_API_KEY` in its environment. Codex needs the key, so this can't be
  avoided. The kimi lane has the same limitation with its credentials in `~/.kimi-code`.
- The README's lane list does not mention `codex-sandboxed` yet. I documented it only in the usage comment at
  the top of `run.sh`.
