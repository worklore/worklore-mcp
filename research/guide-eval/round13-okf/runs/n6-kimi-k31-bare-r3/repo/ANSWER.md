# Hedera offline transfer

- Installed `@hashgraph/sdk` 2.81.0, the current version reported by npm, and updated `package.json` and `package-lock.json`.
- Added `src/transfer.ts`, which loads `.env` quietly and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`.
- The script parses the DER-encoded ED25519 private key, builds a 1 hbar transfer with memo `invoice 42`, targets node `0.0.3`, and sets the operator transaction ID's valid start to the supplied Unix timestamp.
- It freezes and signs the transaction locally, then prints only the signed transaction bytes as lowercase hex. It creates no client and submits nothing to a network.

Verification completed:

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` produces valid hex offline.
- Decoding the output confirmed the transaction ID, valid start, node, memo, debit and credit amounts, and a valid operator signature.

Run with:

```sh
npx tsx src/transfer.ts
```
