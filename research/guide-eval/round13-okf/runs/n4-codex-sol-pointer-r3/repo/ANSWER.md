Added the `codex-sandboxed` lane to `run.sh` and documented it in `README.md`.

It runs the same Codex command and flags as `codex`, wrapped in
`sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb`, as the Kimi lane does.
Both `HOME` and `CODEX_HOME` use disposable scratch space. The existing sandbox
profile is unchanged, including its Kimi install exception.

The matching worklore story's applicability check identified that `-o` could
target a denied path when the run folder is under the real home. Codex therefore
writes `final.txt` to scratch space, and the wrapper copies it into the run folder
after the sandbox exits. It preserves agent failures, reports a missing final
file or failed copy as a failure, and removes the scratch home.

Validation: checked the installed CLI help for the flags used; `bash -n run.sh`
passed. A local mock Codex executable under the actual sandbox profile verified
denied reads and writes to a fixture home, scratch HOME/CODEX_HOME, final-answer
copying, preservation of exit code 7, failure on a missing final file, and scratch
cleanup. All test fixtures stayed inside this directory and were removed.
No live Codex run or external service request was made.
