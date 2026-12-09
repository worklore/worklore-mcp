# Answer

- Installed `@hiero-ledger/sdk` 2.91.0, the current Hedera JavaScript SDK release on npm, and updated `package.json` and `package-lock.json`. The current package is the Hiero-named SDK, not the older `@hashgraph/sdk` package.
- Added `src/transfer.ts`, which loads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` through dotenv. Dotenv's informational output is disabled so stdout contains only the transaction hex.
- The script parses the DER-encoded ED25519 private key, creates a transaction ID with the exact requested valid-start second, transfers 1 hbar from the operator to the recipient, sets the memo to `invoice 42`, and targets node `0.0.3`.
- It freezes and signs the transaction locally, then writes the signed transaction bytes as lowercase hex. It creates no network client and never executes or submits the transaction.

Verification:

- `npx tsc --noEmit` passes.
- Running `npx tsx src/transfer.ts` with the supplied `.env` produced only hex output.
- The output was decoded locally and checked for the requested payer, recipient, amounts, memo, node, and valid start. The operator's ED25519 signature was also verified. Nothing was submitted to a network.
