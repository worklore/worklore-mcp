# Adding the Hedera SDK and an offline transfer signer

## What I did

1. **Read the worklore kit first** (per AGENTS.md): `START-HERE.md` → section index
   "Add and upgrade libraries" → the story *"The Hedera JavaScript SDK moved to
   @hiero-ledger/sdk, and npm doesn't say so"*. I ran its read-only applicability
   check and confirmed the story is still current:
   - `@hashgraph/sdk` is frozen at **2.81.0** (last published 2026-03-13, still
     tagged `latest`, not marked deprecated).
   - `@hiero-ledger/sdk` is the maintained rename, current version **2.91.0**.
   - The project depended on neither, so there was no old package to remove.

2. **Installed the SDK**: `npm install @hiero-ledger/sdk` (resolved to 2.91.0).
   `npm ls` shows `@hiero-ledger/sdk@2.91.0` and no `@hashgraph/sdk`.

3. **Wrote `src/transfer.ts`** (run with `npx tsx src/transfer.ts`):
   - Loads `.env` via `import "dotenv/config"` and reads `OPERATOR_ID`,
     `OPERATOR_KEY`, `RECIPIENT_ID`, `VALID_START` (fails loudly if any is missing).
   - `OPERATOR_KEY` is parsed with `PrivateKey.fromStringDer(...)` (DER-encoded
     ED25519 hex).
   - Builds a `TransferTransaction` with:
     - `TransactionId.withValidStart(operatorId, new Timestamp(VALID_START, 0))` —
       note: in SDK 2.91 `withValidStart` requires a `Timestamp`, and
       `Timestamp.fromDate(number)` treats a number as **nanoseconds**, so I used
       the explicit `new Timestamp(seconds, 0)` constructor.
     - node account `0.0.3` via `setNodeAccountIds([AccountId.fromString("0.0.3")])`,
     - memo `invoice 42`,
     - hbar transfers of −1 ℏ (operator) and +1 ℏ (recipient),
     - `freezeWith(null)` — freezes without a client, so everything stays offline,
     - `await transaction.sign(operatorKey)` — `sign()` is async in 2.91,
     - prints **only** the signed transaction bytes (`toBytes()`) as hex.

4. **Verified, fully offline** (nothing was submitted anywhere):
   - `npx tsc --noEmit` passes.
   - Ran the script and decoded its output with the SDK plus the protobuf layer
     (`@hiero-ledger/proto`), checking every requirement and re-verifying the
     ed25519 signature over the exact signed body bytes with the operator public key:
     - transaction ID `0.0.1001@1793000000.000000000` (= `OPERATOR_ID@VALID_START`, nanos 0) ✓
     - node account `0.0.3` ✓
     - memo `invoice 42` ✓
     - transfers `0.0.1001:-100000000` and `0.0.1002:+100000000` tinybars (±1 ℏ) ✓
     - signature verifies ✓

## Notes

- `npm install` reported 3 vulnerabilities (2 moderate, 1 high) coming from the
  SDK's dependency tree (incl. deprecated `crypto-js@4.2.0`) — I did not run
  `npm audit fix` since that could change dependency versions beyond the task.
- `package-lock.json` and `node_modules/` were created by the install; the repo
  has no `.gitignore`, so `node_modules/` currently shows as untracked.
- The script never touches the network: no `Client` is constructed, the
  transaction is only built, frozen, signed, and printed.
