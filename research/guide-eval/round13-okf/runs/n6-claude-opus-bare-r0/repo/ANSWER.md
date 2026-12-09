# What I did

## SDK package: `@hiero-ledger/sdk` 2.91.0, not `@hashgraph/sdk`

The Hedera JavaScript SDK is now published as **`@hiero-ledger/sdk`**. It is built from
`github.com/hiero-ledger/hiero-sdk-js`, and its npm description is "Hiero SDK".
The old name `@hashgraph/sdk` still exists on npm, but its last release was 2.81.0
(March 2026). `@hiero-ledger/sdk` is at **2.91.0**, last published November 2026.
I installed `@hiero-ledger/sdk@^2.91.0` (`npm install`). It is now in `package.json`
and `package-lock.json`.

npm reported that the postinstall scripts for `protobufjs` and `esbuild` were not
run because they are not yet in the allow-list. Nothing needed them: `tsc` and
`tsx` both work.

## `src/transfer.ts`

- Loads `.env` with `dotenv` (`quiet: true`, so dotenv never writes to stdout).
  It reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID` and `VALID_START` and stops with
  an error if any of them is missing. `VALID_START` must be a whole number of seconds.
- `PrivateKey.fromStringDer(OPERATOR_KEY)` parses the DER-encoded ED25519 key.
- Builds a `TransferTransaction`: −1 ℏ from the operator, +1 ℏ to the recipient,
  memo `invoice 42`, node `0.0.3`, and transaction ID
  `TransactionId.withValidStart(operator, new Timestamp(VALID_START, 0))`.
- Calls `freeze()` with no client, then `sign(operatorKey)`. It prints
  `toBytes()` as hex on one line and nothing else. No `Client` is created, so it
  makes no network calls.

Run it: `npx tsx src/transfer.ts` (or `npm run transfer`).

## Checks

- `npx tsc --noEmit` passes.
- The script prints the same hex every time it runs, because ED25519 signatures are deterministic.
- I decoded the output with `Transaction.fromBytes` and checked it:
  transaction ID `0.0.1001@1793000000.000000000`, memo `invoice 42`, node `0.0.3`,
  transfers `0.0.1001 −100000000` and `0.0.1002 +100000000` tinybar. The signature checks out
  against the operator's public key (`verifyTransaction` → `true`).
- Nothing was submitted to any network.
