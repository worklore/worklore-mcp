# Implementation

- Installed the current npm release of the Hedera JavaScript SDK, `@hashgraph/sdk` 2.81.0, and updated `package.json` and `package-lock.json`.
- Added `src/transfer.ts`, which loads `.env` quietly and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`.
- Parses the operator's DER-encoded ED25519 private key and builds a transfer of exactly 1 hbar from the operator to the recipient.
- Sets the memo to `invoice 42`, the node account ID to `0.0.3`, and the transaction ID's valid start to `VALID_START` Unix seconds with zero nanoseconds.
- Freezes and signs the transaction locally, then writes only the signed transaction bytes as hexadecimal to stdout. No client is created and no network submission is performed.

## Verification

Both commands completed successfully using the supplied test environment:

```sh
npx tsx src/transfer.ts
npx tsc --noEmit
```

The transfer command produced a single line of hexadecimal signed transaction bytes.
