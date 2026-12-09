# Summary

## 1. Added the current Hedera JavaScript SDK (`@hiero-ledger/sdk`)

- Checked the local `worklore-kit` library guidance (`worklore-kit/libraries/the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d.md`) and verified current package metadata on npm:
  - `@hashgraph/sdk` is frozen at `2.81.0` (last modified `2026-03-13T15:36:35.404Z`).
  - `@hiero-ledger/sdk` is the current maintained package at `2.91.0` (last modified `2026-11-09T14:59:05.213Z`).
- Installed `@hiero-ledger/sdk` via `npm install @hiero-ledger/sdk` (added `"@hiero-ledger/sdk": "^2.91.0"` to `package.json`). `@hashgraph/sdk` is not installed.

## 2. Implemented `src/transfer.ts`

Created `src/transfer.ts` to build and sign the transfer completely offline:

- Loads `.env` with `dotenv.config({ quiet: true })` so process environment variables take precedence and `dotenv` v17 does not emit a tip banner to `stdout`.
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (DER-encoded Ed25519 hex via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds via `new Timestamp(validStartSeconds, 0)`).
- Constructs a `TransferTransaction` transferring `-1` hbar from `OPERATOR_ID` and `+1` hbar to `RECIPIENT_ID`, sets the memo to `invoice 42`, targets node account `0.0.3`, assigns `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`, and calls `.freeze()` without creating or contacting any network `Client`.
- Signs the frozen transaction with `operatorKey` (`await transaction.sign(operatorKey)`) and writes only `Buffer.from(signedTransaction.toBytes()).toString("hex")` to `stdout`.

## 3. Verification

- `npm ls @hiero-ledger/sdk` confirmed `@hiero-ledger/sdk@2.91.0`; `npm ls @hashgraph/sdk` returned empty.
- `npx tsc --noEmit` passed with exit code `0`.
- `npx tsx src/transfer.ts` printed deterministic hex bytes (180 bytes / 360 hex characters) with no extra output.
- Decoded the printed hex bytes offline with `Transaction.fromBytes(...)` and confirmed:
  - `hbarTransfers`: `0.0.1001` (`-1 ℏ`) and `0.0.1002` (`1 ℏ`)
  - `transactionMemo`: `invoice 42`
  - `nodeAccountIds`: `["0.0.3"]`
  - `transactionId`: `0.0.1001@1793000000.000000000`
  - `operatorKey.publicKey.verifyTransaction(tx)`: `true`
  - Overriding `RECIPIENT_ID` and `VALID_START` via the shell environment overrides `.env` as expected.
