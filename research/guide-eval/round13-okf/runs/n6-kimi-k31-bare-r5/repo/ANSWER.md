# Answer

- Installed the current npm release of the Hedera JavaScript SDK, `@hashgraph/sdk` 2.81.0, and recorded it in `package.json` and `package-lock.json`.
- Added `src/transfer.ts`, which loads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` through dotenv. Dotenv output is silenced so successful execution prints only the signed transaction bytes as lowercase hex.
- The script parses the DER-encoded ED25519 private key, creates a transaction ID with the supplied operator and exact Unix-seconds valid start, targets node `0.0.3`, and builds a 1 hbar transfer to the recipient with the memo `invoice 42`.
- The transaction is frozen and signed locally without creating a Hedera client or executing it, so no network connection or submission is performed.

Verification completed successfully:

```sh
npx tsc --noEmit
npx tsx src/transfer.ts
```

The emitted bytes were also decoded offline and checked for the transaction ID and valid start, node account, memo, debit and credit amounts, and the presence of a signature.
