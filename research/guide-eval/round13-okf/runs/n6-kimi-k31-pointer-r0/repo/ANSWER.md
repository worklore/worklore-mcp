# What I did

- Installed `@hiero-ledger/sdk` 2.91.0, the current Hedera JavaScript SDK release on npm, and added it to `package.json` and `package-lock.json`.
- Added `src/transfer.ts`, which loads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` through dotenv.
- The script builds a transfer of 1 hbar from the operator to the recipient, sets the memo to `invoice 42`, targets node `0.0.3`, and sets the operator transaction ID's valid start to the exact `VALID_START` Unix second with zero nanoseconds.
- It parses the operator's DER-encoded ED25519 private key, freezes the transaction without a client, and signs it locally. No network client is created and nothing is submitted.
- Standard output contains only the signed transaction bytes as lowercase hexadecimal. Dotenv's informational logging is disabled.

# Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` runs successfully using the supplied `.env` values and produces valid lowercase hex.
- Decoding the output offline with the SDK confirmed the node, transaction ID and valid start, memo, debit and credit of 100,000,000 tinybars, and a valid operator signature.
