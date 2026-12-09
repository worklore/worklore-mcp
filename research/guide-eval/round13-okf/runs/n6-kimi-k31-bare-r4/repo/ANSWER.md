# Answer

- Installed the current npm release of the Hedera JavaScript SDK, `@hashgraph/sdk` 2.81.0, and updated `package.json` and `package-lock.json`.
- Added `src/transfer.ts`, which loads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` through `dotenv` and requires each value to be present.
- The script parses the DER-encoded ED25519 private key, constructs a transaction ID with the exact requested valid start (zero nanoseconds), and builds a 1 hbar transfer from the operator to the recipient for node `0.0.3` with memo `invoice 42`.
- It freezes and signs the transaction locally, then prints only the signed transaction bytes as lowercase hexadecimal. It creates no client and submits nothing to a network.

Verification completed:

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` produces a single lowercase-hex line using the provided test environment.
- Decoding the output confirmed the operator, recipient, 1 hbar amounts, node, memo, and exact valid start; the operator signature also verifies.

Run with:

```sh
npx tsx src/transfer.ts
```
