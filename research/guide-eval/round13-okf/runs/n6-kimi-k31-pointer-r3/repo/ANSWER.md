# What changed

- Installed `@hiero-ledger/sdk` 2.91.0, the current npm release of the Hedera JavaScript SDK under its current Hiero package name, and generated `package-lock.json`.
- Added `src/transfer.ts`, which loads `.env` quietly and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` from the environment.
- The script parses the DER-encoded hex ED25519 private key, builds a 1 hbar transfer with memo `invoice 42`, targets node `0.0.3`, and sets the operator transaction ID's valid start to `VALID_START` with zero nanoseconds.
- It freezes and signs the transaction locally, then prints only the signed transaction bytes as lowercase hex. It creates no client and never submits or connects to a network.

# Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` succeeds and prints only hex.
- The emitted bytes were decoded locally and checked for the expected memo, node, transaction ID, debit and credit amounts, and a valid operator signature.
