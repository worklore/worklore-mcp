Added the current Hedera JavaScript SDK, published as `@hiero-ledger/sdk` (npm latest: 2.91.0), and recorded its dependency resolution in `package-lock.json`.

Implemented `src/transfer.ts`. Run it with:

```sh
npx tsx src/transfer.ts
```

It loads `.env` through dotenv and reads `OPERATOR_ID`, `OPERATOR_KEY` (DER-encoded hex), `RECIPIENT_ID`, and `VALID_START` (integer Unix seconds). It builds a 1 hbar debit from the operator and credit to the recipient, sets memo `invoice 42`, selects node `0.0.3`, and sets the transaction ID to the operator with the supplied valid start and zero nanoseconds. It freezes and signs locally, then prints only the signed transaction bytes as hexadecimal plus a newline. No client is created and no transaction is submitted.

Validation: `npx tsc --noEmit` passed. Ran the script with the supplied test environment, decoded the output, checked the transfer amounts, memo, node, transaction ID and timestamp, and verified the signature using the operator public key. Removed the temporary output after verification.

Added `.gitignore` entries for dependencies and `.env`.
