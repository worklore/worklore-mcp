# Summary

## 1. Added the Current Hedera JavaScript SDK (`@hiero-ledger/sdk`)

- Checked npm for the active Hedera JavaScript SDK package. The legacy `@hashgraph/sdk` package stopped at `2.81.0` (last modified `2026-03-13`), while active releases moved under the Hiero namespace at `@hiero-ledger/sdk` (`2.91.0`, last modified `2026-11-09`, same repository `hiero-ledger/hiero-sdk-js`).
- Installed dependencies and added `@hiero-ledger/sdk@^2.91.0` to `package.json` (`npm install && npm install @hiero-ledger/sdk`).

## 2. Implemented Offline Transaction Builder and Signer (`src/transfer.ts`)

- Loaded environment variables with `dotenv.config({ quiet: true })` so `.env` test values are read without suppressing environment overrides or printing dotenv v17's banner to stdout.
- Parsed `OPERATOR_ID`, `OPERATOR_KEY` (ED25519 DER-encoded hex via `PrivateKey.fromStringDer`), `RECIPIENT_ID`, and `VALID_START` (Unix seconds via `new Timestamp(seconds, 0)`).
- Built a `TransferTransaction` offline (without constructing a `Client` or making any network calls):
  - Transfers `-1 ℏ` from `OPERATOR_ID` and `+1 ℏ` to `RECIPIENT_ID`.
  - Sets transaction memo to `invoice 42` (using `TREASURY_MEMO_PREFIX` from `src/index.ts`).
  - Targets node account `0.0.3`.
  - Sets transaction ID via `TransactionId.withValidStart(operatorId, validStart)`.
  - Calls `.freeze()` and `await transaction.sign(operatorKey)`.
- Serialized the signed transaction via `toBytes()` and printed only the hex-encoded bytes to stdout.

## 3. Verification

- `npx tsc --noEmit` passed with exit code `0`.
- `npx tsx src/transfer.ts` exited with code `0` and printed only the 360-character (180-byte) lowercase hex string of the signed transaction.
- Decoded the emitted hex bytes with `Transaction.fromBytes(...)` and verified:
  - Type is `TransferTransaction`
  - Hbar transfers: `0.0.1001` (`-1 ℏ`) and `0.0.1002` (`1 ℏ`)
  - Memo: `invoice 42`
  - Node account IDs: `["0.0.3"]`
  - Transaction ID: `0.0.1001@1793000000.000000000`
  - Signature verifies against `operatorKey.publicKey.verifyTransaction(tx)` (`true`)
  - Overriding environment variables on the command line (e.g. `VALID_START`, `RECIPIENT_ID`) updates the transaction accordingly.
