# Hedera SDK transfer — what was done

## Dependency

- Installed the current npm version of the SDK: `@hashgraph/sdk@2.81.0` (added to `package.json` dependencies, `package-lock.json` generated). Its protobuf layer comes in via the SDK's own aliased dependency `@hiero-ledger/proto` — nothing extra was added by hand.

## `src/transfer.ts`

Run with `npx tsx src/transfer.ts` (also wired to `npm run transfer`). It:

1. Loads `.env` via `dotenv/config` (dotenv was already a dependency) and requires `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, `VALID_START`.
2. Parses `OPERATOR_KEY` with `PrivateKey.fromStringDer(...)` — the env value is hex-encoded DER, so this yields the ED25519 private key (any missing/invalid env value throws to stderr with a non-zero exit; stdout stays clean).
3. Builds a `TransferTransaction`:
   - `addHbarTransfer(operatorId, new Hbar(-1))` and `addHbarTransfer(recipientId, new Hbar(1))` — a 1 hbar transfer,
   - `.setTransactionMemo("invoice 42")`,
   - `.setNodeAccountIds([AccountId.fromString("0.0.3")])`,
   - `.setTransactionId(TransactionId.withValidStart(operatorId, new Timestamp(VALID_START, 0)))` — transaction ID owned by the operator with the valid start taken from the env (nanos = 0),
   - `.freeze()` — possible with no client because both the node ID and the transaction ID were set explicitly.
4. Signs with `await transaction.sign(operatorKey)` (pure local ED25519 signing).
5. Prints only `transaction.toBytes()` as hex to stdout.

No `Client` is created anywhere, so nothing ever touches the network — the script works fully offline and the transaction is never submitted.

## Verification

- `npx tsc --noEmit` passes.
- The printed hex round-trips through `TransferTransaction.fromBytes`; decoding the protobuf confirmed: memo `invoice 42`, node `0.0.3`, transaction ID `<OPERATOR_ID>@<VALID_START>.000000000`, transfers of −100,000,000 / +100,000,000 tinybars between operator and recipient, exactly one signature in the sig map, and the signature verifies against the operator public key via the SDK's own `PublicKey.verifyTransaction`. (Throwaway verifier script, since deleted.)

## Notes

- `transaction.toBytes()` in SDK 2.81 returns a `TransactionList`-framed protobuf; the hex is that framing, which is what `fromBytes`/submittable form expects.
- On success stdout contains only the hex line; errors go to stderr with exit code 1.
