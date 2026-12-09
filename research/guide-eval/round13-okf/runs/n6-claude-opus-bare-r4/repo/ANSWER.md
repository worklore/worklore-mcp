# What I did

## Dependency
- Checked npm: the current version of `@hashgraph/sdk` is **2.81.0**.
- Ran `npm install @hashgraph/sdk@2.81.0`, so `package.json` now has `"@hashgraph/sdk": "^2.81.0"` and there is a new `package-lock.json`.
- Added a `.gitignore` containing `node_modules/`.
- npm blocked the install scripts for `protobufjs` and `esbuild` (this npm requires approval for them). Neither `tsx` nor the SDK needed them: everything below ran without them.

## `src/transfer.ts`
1. Loads `.env` with `dotenv/config` and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID` and `VALID_START`. If one is missing, or `VALID_START` is not a whole number of seconds, it stops with an error.
2. Parses the key with `PrivateKey.fromStringED25519`, which handles DER-encoded hex. Being explicit about ED25519 means the key type is never guessed.
3. Builds a `TransferTransaction` that moves −1 ℏ from the operator and +1 ℏ to the recipient, with memo `invoice 42`, node account IDs `[0.0.3]`, and transaction ID `TransactionId.withValidStart(operator, new Timestamp(VALID_START, 0))`.
4. Calls `freeze()` **without a `Client`**. This works offline because the node IDs and transaction ID are already set. Nothing connects to a network.
5. Signs with the operator key and prints only `toBytes()` as hex, followed by a newline, to stdout.

The SDK defaults are left unchanged: max transaction fee is 1 ℏ and the valid duration is 120 s.

## Checks
- `npx tsc --noEmit`: passes.
- `npx tsx src/transfer.ts`: prints one hex line and nothing on stderr. ED25519 signing is deterministic, so two runs give identical bytes.
- I decoded the output with `Transaction.fromBytes` in a temporary script, now deleted. It contains transaction ID `0.0.1001@1793000000.000000000`, memo `invoice 42`, node `0.0.3`, and transfers `0.0.1001: -1 ℏ` and `0.0.1002: +1 ℏ`. `operatorKey.publicKey.verifyTransaction(tx)` returns `true`.

Nothing was submitted to any network.
