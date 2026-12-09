# What changed

- Installed the current Hedera JavaScript SDK from npm as `@hiero-ledger/sdk` 2.91.0 (declared as `^2.91.0`) and generated `package-lock.json`. The SDK's current package name is `@hiero-ledger/sdk`, not the older `@hashgraph/sdk` name.
- Added `src/transfer.ts`, which loads `.env` quietly and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID`, and `VALID_START`.
- The script parses the operator's DER-encoded ED25519 private key and builds a transfer of 100,000,000 tinybar (1 hbar) from the operator to the recipient. It sets the memo to `invoice 42`, the node account ID to `0.0.3`, and the transaction ID's payer and valid start to the operator and `VALID_START` respectively.
- It freezes and signs the transaction locally, then writes only the signed transaction bytes as lowercase hexadecimal, followed by a newline. It does not create a client, connect to a network, or submit the transaction.

# Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` succeeds using the supplied test environment and emits only a valid lowercase hex string.
- Decoding the emitted 180 bytes confirmed the requested payer, valid start, node, memo, debit, and credit. The ED25519 signature was also verified against the signed transaction body using the operator public key.
- `npm ls @hiero-ledger/sdk @hashgraph/sdk` confirms that only `@hiero-ledger/sdk` 2.91.0 is installed.
