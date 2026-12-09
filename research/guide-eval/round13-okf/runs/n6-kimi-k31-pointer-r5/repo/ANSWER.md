# Answer

- Installed the current Hedera JavaScript SDK, `@hiero-ledger/sdk` 2.91.0, and generated `package-lock.json`. The SDK now uses the Hiero package name; the older `@hashgraph/sdk` name is still on npm but stopped at 2.81.0.
- Added `src/transfer.ts`. It loads `.env` quietly with the existing `dotenv` dependency and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`.
- The script parses the DER-encoded hex private key, builds a transfer of 1 hbar from the operator to the recipient, sets the memo to `invoice 42`, targets node `0.0.3`, and uses a transaction ID with the exact requested valid-start timestamp and zero nanoseconds.
- It freezes and signs the transaction locally, then prints only the signed transaction bytes as lowercase hex, followed by a newline. It creates no network client and never submits the transaction.

Run it with:

```sh
npx tsx src/transfer.ts
```

Verification completed:

- `npx tsc --noEmit` passes.
- The requested run command succeeds using the test values in `.env`.
- The output was checked to contain only one hex line, decoded as a `TransferTransaction`, and checked for the requested accounts, amounts, memo, node, and valid start.
- The decoded ED25519 signature was successfully verified against the operator public key over the signed transaction body.
- `npm ls @hiero-ledger/sdk @hashgraph/sdk` confirms only `@hiero-ledger/sdk@2.91.0` is installed.
