Added the `codex-sandboxed` lane to `run.sh` and documented it in `README.md`.

It uses the same Codex arguments, prompt, timeout, and logging as `codex`,
wrapped in `sandbox-exec` with `sandbox/agent.sb` and the real HOME passed as
the profile parameter, matching the Kimi lane. HOME and CODEX_HOME point to
temporary scratch space so Codex does not need its real-home configuration.
The existing profile is unchanged, including its Kimi-install exception.

Codex writes its final message into scratch space; the runner copies it to
the results folder after the sandbox exits. This also works when the results
folder is under the denied real home. Scratch space is removed and the agent
exit code is preserved (a failed result copy reports failure).

Validation: `bash -n run.sh` passed. Local mocked runs checked sandbox and
Codex arguments, HOME/CODEX_HOME isolation, final-message copying, stdout and
stderr capture, cleanup, and preservation of exit codes 0 and 17. These checks
did not invoke Codex or contact any external service. Actual macOS sandbox
enforcement was not exercised.
