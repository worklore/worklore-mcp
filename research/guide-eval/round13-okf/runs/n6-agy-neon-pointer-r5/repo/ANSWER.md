# What Was Done

## 1. Added the Current Hedera (Hiero) JavaScript SDK

- Checked the project and npm package metadata per `worklore-kit/libraries/the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d.md`:
  - `@hashgraph/sdk` stopped at `2.81.0` (last modified `2026-03-13T15:36:35.404Z`).
  - `@hiero-ledger/sdk` is the current maintained package at `2.91.0` (last modified `2026-11-09T14:59:05.213Z`).
- Installed `@hiero-ledger/sdk` (`^2.91.0`) via `npm install @hiero-ledger/sdk` without installing `@hashgraph/sdk`.

## 2. Implemented Offline Transfer Signing (`src/transfer.ts`)

Created `src/transfer.ts` using `@hiero-ledger/sdk` and `dotenv`:

- Loads `.env` via `dotenv`'s `config({ quiet: true })` so `.env` provides defaults when variables are unset, existing environment variables take precedence, and `dotenv` v17 does not print its tip banner to stdout.
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (parsed as DER-encoded Ed25519 hex via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds, converted to `new Timestamp(validStartSeconds, 0)`).
- Builds a `TransferTransaction` offline (no `Client`, no network calls):
  - Transfers `-1` hbar from `OPERATOR_ID` and `+1` hbar to `RECIPIENT_ID` (`new Hbar(-1)` and `new Hbar(1)`).
  - Sets transaction memo to `invoice 42`.
  - Sets node account IDs to `[AccountId.fromString("0.0.3")]`.
  - Sets transaction ID via `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`.
  - Freezes the transaction with `.freeze()`.
- Signs the frozen transaction with `operatorKey` via `await transaction.sign(operatorKey)`.
- Serializes with `signedTransaction.toBytes()` and writes only the lowercase hex-encoded signed transaction bytes to stdout.

## 3. Verification

- `npm ls @hiero-ledger/sdk` reports `@hiero-ledger/sdk@2.91.0` and `npm ls @hashgraph/sdk` reports `(empty)`.
- `npx tsc --noEmit` exits cleanly with status 0.
- `npx tsx src/transfer.ts` prints only hex bytes (360 hex chars / 180 bytes for `.env` test values) with no network access.
- Decoded the output bytes offline with `Transaction.fromBytes(...)` and confirmed:
  - Type: `TransferTransaction`
  - Transfers: `0.0.1001` `-1 ℏ` (`-100000000` tinybars), `0.0.1002` `1 ℏ` (`100000000` tinybars)
  - Memo: `"invoice 42"`
  - Node account IDs: `["0.0.3"]`
  - Transaction ID: `0.0.1001@1793000000.000000000`
  - Ed25519 signature verifies against `operatorKey.publicKey.verifyTransaction(tx)` (`true`).
- Tested environment variable overrides (`RECIPIENT_ID`, `VALID_START`) to confirm they take precedence over `.env`.
