# Summary

## 1. Added the current Hedera JavaScript SDK (`@hiero-ledger/sdk`)

- Installed `@hiero-ledger/sdk` (`^2.91.0`, resolved to `2.91.0`) via `npm install @hiero-ledger/sdk`, updating `package.json` and `package-lock.json`.
- Used `@hiero-ledger/sdk` rather than the legacy `@hashgraph/sdk` package, because the Hedera/Hiero JavaScript SDK moved to `@hiero-ledger/sdk` (current `2.91.0`), whereas `@hashgraph/sdk` stopped receiving updates at `2.81.0` (2026-03-13).

## 2. Implemented `src/transfer.ts`

Created `src/transfer.ts` to build and sign the transaction completely offline without creating a network client or submitting anything:

- Loads `.env` with `dotenv.config({ quiet: true })` so `dotenv` v17 does not emit banner output to stdout while still letting callers override values through process environment variables.
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (parsed as DER-encoded hex via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds, converted to `new Timestamp(validStartSeconds, 0)`).
- Builds a `TransferTransaction` transferring `1` hbar (`-1` hbar from `OPERATOR_ID`, `+1` hbar to `RECIPIENT_ID`), sets the transaction memo to `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`), sets node account IDs to `[AccountId.fromString("0.0.3")]`, sets the transaction ID via `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`, and calls `.freeze()` offline.
- Signs the frozen transaction with `operatorKey` via `await transaction.sign(operatorKey)` and prints only the signed transaction bytes (`toBytes()`) encoded as lowercase hex.

## 3. Verification

- `npx tsc --noEmit` passed with no errors.
- `npx tsx src/transfer.ts` ran offline and printed only the 360-character (180-byte) hex string of the signed transaction:
  ```
  0ab1012aae010a440a0d0a0608c084fcd606120318e907120218031880c2d72f22020878320a696e766f696365203432721a0a180a0a0a0318e90710ff83af5f0a0a0a0318ea07108084af5f12660a640a2097e9921e6f6dc54c232342fcc19532353b87f8b5a02bede43a56da6bfb1a2a351a403aa49f428e2e0dafc462122b9930e788414382a4e0c7a3c339f6234eb097e8e9fee6a7e1cec38a9604b285f7adf107c8840b1ea0e8ee8d4edf91d03aec04a003
  ```
- Decoded the output offline with `Transaction.fromBytes(...)` and confirmed:
  - Type: `TransferTransaction`
  - Transfers: `0.0.1001` `-1 ℏ`, `0.0.1002` `1 ℏ`
  - Memo: `"invoice 42"`
  - Node account IDs: `["0.0.3"]`
  - Transaction ID: `0.0.1001@1793000000.000000000`
  - Signature verified (`true`) against `operatorKey.publicKey.verifyTransaction(...)`.
- Verified `npm ls @hiero-ledger/sdk` shows `@hiero-ledger/sdk@2.91.0` and `@hashgraph/sdk` is not installed.
- Verified environment variable overrides take precedence over `.env`.
