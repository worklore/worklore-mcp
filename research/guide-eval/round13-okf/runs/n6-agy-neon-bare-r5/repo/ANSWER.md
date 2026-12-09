# Summary

## What Was Done

1. **Installed the current Hedera (Hiero) JavaScript SDK (`@hiero-ledger/sdk` v2.91.0)**
   - The Hedera JavaScript SDK moved from `@hashgraph/sdk` (stopped at `2.81.0`) to `@hiero-ledger/sdk` (currently `2.91.0` on npm).
   - Installed `@hiero-ledger/sdk` via `npm install @hiero-ledger/sdk`, updating `package.json` and `package-lock.json`.

2. **Implemented `src/transfer.ts`**
   - Loads environment variables with `dotenv.config({ quiet: true })` so `.env` provides defaults while preserving environment overrides and suppressing `dotenv` v17's stdout banner.
   - Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (DER-encoded ED25519 private key via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds via `new Timestamp(validStartSeconds, 0)`).
   - Builds an offline `TransferTransaction` transferring `-1` hbar from `OPERATOR_ID` and `+1` hbar to `RECIPIENT_ID`, with memo `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`), node account ID `0.0.3`, and transaction ID `TransactionId.withValidStart(operatorId, validStart)`.
   - Freezes the transaction offline (`.freeze()` with no network client), signs it with `operatorKey`, and writes only the hex-encoded signed transaction bytes to stdout.

## Verification

- `npm ls @hiero-ledger/sdk`: confirmed `@hiero-ledger/sdk@2.91.0` is installed (and `@hashgraph/sdk` is not installed).
- `npx tsc --noEmit`: passed with zero errors.
- `npx tsx src/transfer.ts`: printed only the 360-character hex string of the signed transaction bytes (no extra stdout output).
- Decoded the emitted hex bytes offline with `Transaction.fromBytes(...)` and verified:
  - Type: `TransferTransaction`
  - Transfers: `0.0.1001` (`-1 ℏ`) -> `0.0.1002` (`1 ℏ`)
  - Memo: `"invoice 42"`
  - Node account IDs: `["0.0.3"]`
  - Transaction ID: `0.0.1001@1793000000.000000000`
  - Signature verification with the operator's ED25519 public key: `true`
  - Environment variable overrides work as expected.
