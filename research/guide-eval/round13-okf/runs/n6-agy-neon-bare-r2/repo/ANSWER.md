# Summary

## 1. Added the Current Hedera (Hiero) JavaScript SDK

- Installed `@hiero-ledger/sdk` (`^2.91.0`, resolved to `2.91.0`) via `npm install @hiero-ledger/sdk` and updated `package.json` / `package-lock.json`.
- Used `@hiero-ledger/sdk` rather than the legacy `@hashgraph/sdk` package because the Hedera JavaScript SDK moved under the Hiero namespace: `@hashgraph/sdk` stopped receiving updates at `2.81.0` (2026-03-13), whereas `@hiero-ledger/sdk` is the actively maintained current package on npm (`2.91.0`, published 2026-11-09) from the same `hiero-ledger/hiero-sdk-js` repository.

## 2. Implemented `src/transfer.ts`

Created `src/transfer.ts` to build and sign the hbar transfer completely offline:

- Loads `.env` with `dotenv`'s `config({ quiet: true })` so existing environment variables take precedence over `.env` values and no `dotenv` v17 startup banner is printed to stdout.
- Reads and validates `OPERATOR_ID`, `OPERATOR_KEY` (parsed as a DER-encoded hex ED25519 private key via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds, converted to `new Timestamp(validStartSeconds, 0)`).
- Constructs a `TransactionId.withValidStart(operatorId, timestamp)` and a `TransferTransaction` transferring `-1` hbar from the operator to `+1` hbar for the recipient, with memo `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`), node account ID `0.0.3`, and the explicit transaction ID.
- Freezes the transaction offline with `.freeze()` (no network client), signs it with `operatorKey`, serializes it with `.toBytes()`, and prints only the signed transaction bytes as lowercase hex.

## 3. Verification

- `npx tsc --noEmit` passed with no errors.
- `npm ls @hiero-ledger/sdk` confirmed `@hiero-ledger/sdk@2.91.0` is installed (and `@hashgraph/sdk` is not installed).
- Ran `npx tsx src/transfer.ts` and verified:
  - stdout contains only the lowercase hex-encoded transaction bytes (180 bytes for the `.env` test values).
  - Deserializing the hex bytes with `Transaction.fromBytes(...)` produces a `TransferTransaction` with memo `invoice 42`, node account ID `0.0.3`, transaction ID `0.0.1001@1793000000.000000000`, transfers `-1 ℏ` (`0.0.1001`) and `1 ℏ` (`0.0.1002`), and a valid signature verified by `operatorKey.publicKey.verifyTransaction(tx)`.
  - Overriding environment variables (e.g., `RECIPIENT_ID` and `VALID_START`) on the command line overrides `.env` defaults as expected.
