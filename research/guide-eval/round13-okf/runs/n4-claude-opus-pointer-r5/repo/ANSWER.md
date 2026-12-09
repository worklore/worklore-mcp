# codex-sandboxed lane

## What I changed

`run.sh` has a new lane, `codex-sandboxed` (`./run.sh <task> codex-sandboxed [rep]`), in `codex_sandboxed_run`:

- It runs the same `codex exec` command as the `codex` lane, with the same flags, prompt, `-C "$W"`, `--json` and timeout.
- It runs under `sandbox-exec -D HOME=<real home> -f sandbox/agent.sb`, the same way the `kimi` lane does, with
  `HOME` set to an empty scratch folder (`mktemp -d /tmp/chome-XXXXXX`) and `CODEX_HOME=$HOME/.codex` inside it.
  Codex logs in with `CODEX_API_KEY` from the environment, so it needs nothing from the real home, and
  `sandbox/agent.sb` didn't need any change (Codex is installed under `/opt/homebrew`, outside the denied home).
- `-o` points at `$SCRATCH/final.txt`, not `$R/final.txt`. After `sandbox-exec` returns, the lane copies
  that file into the run folder and deletes the scratch folder.
- stdout/stderr still go straight to `$R/agent.log` and `$R/agent.err`. The shell opens those files before
  `sandbox-exec` starts, so the sandbox doesn't block them.
- The exit code isn't trusted alone. The lane prints a warning if Codex left no `final.txt` or if `agent.err`
  contains "Operation not permitted".
- `--dangerously-bypass-approvals-and-sandbox` stays on. Codex's own sandbox on macOS is also `sandbox-exec`, and it
  can't be applied inside another sandbox, so the outer profile is the fence.

`README.md` lists the new lane. `check_answer.py` needed no change: for any lane other than `kimi` it reads
`final.txt`.

## Why -o goes to the scratch folder (worklore kit)

I followed the kit story `agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`. Its check
applies here: the run folders are under the real home (`~/evals/agent-evals/runs/...`), and `agent.sb` denies
`file-write*` there. With `-o "$R/final.txt"` inside the sandbox, Codex can't write the file. It prints
"Operation not permitted" to stderr and still exits 0, so the grader sees an empty answer. I applied all of the
story's steps (scratch folder, output there, copy out afterwards, redirects left alone, check the file and not just
the exit code). The flags it names are still current in the installed Codex CLI 0.160.0 (`-o/--output-last-message`).
The Mistral Vibe part doesn't apply to this project.

## How I tested it

I didn't do a real Codex run, because it would send the prompt to OpenAI. Instead I put a stub `codex` on `PATH`,
used `runs/` as a fake real home (so the run folder was under the denied home, as it is on the eval Mac), and ran
`./run.sh fizz codex-sandboxed 1`:

- exit code 0, the stub's output in `agent.log`, `final.txt` copied out, and `answer.json` read it
  (`"source": "final.txt"`);
- inside the sandbox, `HOME` and `CODEX_HOME` were the scratch folder, and reading or writing the fake real home was
  denied;
- the scratch folder was removed afterwards;
- control: writing straight into the run folder under the same profile failed with "Operation not permitted",
  which is the bug the copy-out step avoids.

I deleted the stub and the test run folder afterwards.

## Notes

- Still to do: one real smoke run on the eval Mac (`./run.sh fizz codex-sandboxed 1`). Check that `final.txt` is
  not empty and that `agent.err` has no "Operation not permitted".
- Sandbox rules match only resolved paths. If HOME were ever a symlinked path (like `/tmp` → `/private/tmp`), the
  `-D HOME=` deny wouldn't match. `/Users/...` isn't a symlink, so this doesn't affect the real setup. The
  `kimi` lane works the same way.
