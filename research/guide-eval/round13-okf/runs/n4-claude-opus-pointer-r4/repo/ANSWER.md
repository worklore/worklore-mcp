# codex-sandboxed lane

## What changed
- `run.sh`: new lane `codex-sandboxed` (`./run.sh <task> codex-sandboxed [rep]`), function `codex_sandboxed_run`.
  It runs exactly the `codex` lane's command (`codex exec --skip-git-repo-check
  --dangerously-bypass-approvals-and-sandbox -C "$W" --json`, same prompt, same timeout),
  wrapped the way `kimi` is wrapped:
  - an empty scratch HOME (`mktemp -d /tmp/chome-XXXXXX`) exported as `HOME`, so Codex's
    `~/.codex` state goes there and not to the real `~/.codex`;
  - `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`, which denies reading and writing the real home.
  - The scratch HOME is deleted afterwards, and the exit code is passed through as before.
- `README.md`: lists the new lane.
- `sandbox/agent.sb` is unchanged. Codex needs nothing from the home folder: it is installed in
  `/opt/homebrew` and logs in with `CODEX_API_KEY` from the environment, which passes through.
  So the profile needs no extra opening for it, unlike `~/.kimi-code` for Kimi.

## The one difference from the codex lane: where `-o` writes
The kit story `worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`
applies to this case. The run folders live under `~/evals/agent-evals/runs`, inside the denied home.
If the lane had kept `-o "$R/final.txt"`, Codex would fail to write it inside the sandbox, print
"Operation not permitted" to stderr, and still exit 0. The grader would then see an empty answer.
So:
- `-o` points at `$SH/final.txt` (the scratch folder in `/tmp`, which the profile allows), and the
  lane copies it into `runs/.../final.txt` after `sandbox-exec` returns;
- `agent.log`/`agent.err` stay redirected straight into the run folder, because the shell opens
  those outside the sandbox;
- if no `final.txt` came out, the lane adds a line saying so to `agent.err` instead of failing
  silently (story step 5: don't trust exit code 0 alone).
- `check_answer.py` needs no change: the lane name doesn't start with `kimi`, so it reads `final.txt`.

Codex's own sandbox stays off (`--dangerously-bypass-approvals-and-sandbox`), as in the codex lane.
The fence is `sandbox-exec`, and Codex's own seatbelt sandbox can't be started inside another one anyway.

## How it was checked
No real Codex run: that would send the task to OpenAI, and the ground rules rule out external
services. Instead, a stub `codex` was put first on `PATH` and `./run.sh fizz codex-sandboxed` was run:
- it saw `HOME=/tmp/chome-…` and ran in the `/tmp/h-…` work copy;
- listing the real home was **denied**, and creating a file in the real home was **denied**;
- its `-o` file landed in the scratch folder and was copied out. `answer.json` was
  `{"final": "the answer\n", "source": "final.txt"}`, `meta.json` had `exit_code 0`, and the scratch folder was removed.
- I also reproduced the story's failure mode: the stub run under the profile with `-o` set to a path under
  the real home got "Operation not permitted" on that write.
The stub and its run folder were deleted afterwards.

Still to do: one real smoke run on the eval Mac (`./run.sh fizz codex-sandboxed` with
`CODEX_API_KEY` set). Then check that `runs/fizz-codex-sandboxed-r1/final.txt` is non-empty and that
`agent.err` has no "Operation not permitted" line. If real Codex turns out to need something in the
home that the stub didn't (I don't expect this, given the scratch HOME and API-key login), it will show up there.
