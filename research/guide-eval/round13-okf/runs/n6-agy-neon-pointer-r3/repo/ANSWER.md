# Summary

## Package installed

Installed `@hiero-ledger/sdk` (`^2.91.0`, resolved to `2.91.0`) rather than the legacy `@hashgraph/sdk` package.

Before installing, we checked the `worklore-kit` guidance and verified current npm registry metadata:
- `@hashgraph/sdk` stopped at `2.81.0` (`time.modified`: `2026-03-13T15:36:35.404Z`).
- `@hiero-ledger/sdk` is the active successor package at `2.91.0` (`time.modified`: `2026-11-09T14:59:05.213Z`).

Only `@hiero-ledger/sdk` is installed (`npm ls @hashgraph/sdk` is empty).

## Implementation (`src/transfer.ts`)

Created `src/transfer.ts` to build and sign an offline HBAR transfer transaction:
- Loads `.env` via `dotenv.config({ quiet: true })` so `dotenv` v17 does not emit banner logs to stdout, while preserving any environment variables already set in the process.
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (DER-encoded hex ED25519 private key via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds, converted to `new Timestamp(validStartSeconds, 0)`).
- Builds a `TransferTransaction` with:
  - Node account ID `0.0.3` (`setNodeAccountIds`)
  - Transaction ID `TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0))`
  - Memo `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`)
  - Transfers of `-1` HBAR from `OPERATOR_ID` and `+1` HBAR to `RECIPIENT_ID`
- Calls `.freeze()` offline (without constructing a `Client` or contacting any network), signs with `await transaction.sign(operatorKey)`, serializes with `transaction.toBytes()`, and prints only the hex-encoded signed transaction bytes to stdout.

## Verification

- `npm ls @hiero-ledger/sdk` shows `@hiero-ledger/sdk@2.91.0`; `npm ls @hashgraph/sdk` is empty.
- `npx tsc --noEmit` exits with code 0.
- `npx tsx src/transfer.ts` runs offline and prints a single deterministic line of lowercase hex bytes.
- Decoded the output bytes with `Transaction.fromBytes` and `@hiero-ledger/proto`:
  - Confirmed `TransferTransaction` for node `0.0.3`, memo `invoice 42`, transaction ID `0.0.1001@1793000000.000000000`, and transfers `-100000000` tinybars (`0.0.1001`) / `+100000000` tinybars (`0.0.1002`).
  - Cryptographically verified the Ed25519 signature over `signedTransaction.bodyBytes` against the operator's public key.
  - Verified environment variable overrides take precedence over `.env`.
