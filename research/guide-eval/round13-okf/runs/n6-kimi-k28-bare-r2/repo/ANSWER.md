# Hedera offline transfer builder

## What was done

1. **Added the Hedera JavaScript SDK** — installed `@hashgraph/sdk@2.81.0` (the current version tagged `latest` on npm at the time of writing) into `package.json` / `package-lock.json`. The project already had `tsx` (to run the script) and `dotenv` (to load `.env`), so no other dependencies were added.

2. **Wrote `src/transfer.ts`** — run with `npx tsx src/transfer.ts` (also wired to `npm run transfer`). It:
   - loads `.env` via `import "dotenv/config"` and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START` (validated as a non-negative integer of Unix seconds);
   - parses the operator key with `PrivateKey.fromStringED25519`, which accepts DER-encoded hex;
   - builds a `TransferTransaction` with:
     - transaction ID from `TransactionId.withValidStart(operatorId, new Timestamp(VALID_START, 0))`,
     - node account ID `0.0.3`,
     - memo `invoice 42`,
     - hbar transfers of −1 hbar (operator) and +1 hbar (recipient), expressed via `Hbar.fromTinybars(±100_000_000)`;
   - calls `.freeze()` with no client — this works fully offline because the node account IDs and transaction ID are set explicitly (nothing is fetched or submitted);
   - signs with `await transaction.sign(operatorKey)` and prints only the signed transaction bytes as hex: `toBytesAsync()` returns the protobuf `TransactionList` whose single entry is the `SignedTransaction` (body bytes + signature map).

3. **Verified (all offline, nothing submitted anywhere)**:
   - `npx tsc --noEmit` passes.
   - `npx tsx src/transfer.ts` prints a single hex line; two runs produce identical output (ed25519 signing is deterministic and every field is pinned).
   - Decoding the printed bytes with the SDK's protobuf library confirms: `transactionID.accountID` = operator, `transactionValidStart.seconds` = `VALID_START` from `.env`, `nodeAccountID` = `0.0.3`, memo = `invoice 42`, transfers = −100,000,000 / +100,000,000 tinybars, and one ed25519 signature.
   - A cryptographic check confirms the signature's public key equals the public key derived from `OPERATOR_KEY` and that the ed25519 signature is valid over the transaction body bytes.

## Notes

- The SDK's sync `Transaction.toBytes()` is gone in 2.81.0 (async `toBytesAsync()` is the current API), and `sign()` returns a promise — both are awaited in the script.
- `npm install` reported 11 audit vulnerabilities and a deprecation warning in transitive dependencies (`crypto-js`); these come from the SDK's dependency tree and were left as-is.
