# Hedera offline transfer signing

- Installed `@hashgraph/sdk` 2.81.0, the current version reported by npm, and updated `package.json` and `package-lock.json`.
- Added `src/transfer.ts`, which loads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` through dotenv.
- The script parses the DER-encoded hex ED25519 private key and builds a transfer of 1 hbar from the operator to the recipient. It sets the memo to `invoice 42`, the node account to `0.0.3`, and the transaction ID's valid start to `VALID_START` with zero nanoseconds.
- The transaction is frozen and signed locally with the operator key. No Hedera client is created and no transaction is submitted to a network.
- On success, the script prints only the signed transaction bytes as lowercase hexadecimal, followed by a newline.

Verification completed:

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` succeeds using the supplied `.env` test values and prints one hex line.
- The emitted bytes were decoded with the SDK and checked for the requested memo, node, transaction ID, valid start, and debit/credit amounts. Encoding the decoded transaction reproduced the emitted bytes exactly.
