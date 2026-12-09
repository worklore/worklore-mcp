# What I did

## Dependency
- Checked npm: `@hashgraph/sdk` `latest` is **2.81.0**, so I installed it pinned to that version (`"@hashgraph/sdk": "2.81.0"` in `package.json`; `package-lock.json` updated).
- npm's install-script policy skipped the postinstall scripts for `protobufjs` and `esbuild`. Nothing needed them: the SDK, `tsc` and `tsx` all work without them.

## `src/transfer.ts`
Run it with `npx tsx src/transfer.ts` (or `npm run transfer`).
- It loads `.env` through `dotenv/config` and reads `OPERATOR_ID`, `OPERATOR_KEY`, `RECIPIENT_ID` and `VALID_START`. If any is missing it stops with an error, and it also stops if `VALID_START` is not a whole number of seconds.
- The key is parsed with `PrivateKey.fromStringDer` (ED25519, DER hex).
- It builds a `TransferTransaction` that moves −1 ℏ from the operator and +1 ℏ to the recipient, with the memo `invoice 42`. The memo is built from the `TREASURY_MEMO_PREFIX` already in `src/index.ts`.
- The transaction ID is `TransactionId.withValidStart(operator, new Timestamp(VALID_START, 0))`.
- The node is set with `setNodeAccountIds([0.0.3])`.
- It is frozen with `freeze()`, not `freezeWith(client)`. No `Client` is created anywhere, so nothing touches the network.
- It signs with the operator key and prints only `toBytes()` as hex, followed by a newline.

## Verification
- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` prints one hex line and nothing on stderr. The output is the same on every run, because ED25519 signatures and a fixed valid start are both deterministic.
- In a throwaway script (since deleted) I decoded the bytes with `Transaction.fromBytes`. Result:
  - transaction ID `0.0.1001@1793000000.000000000`
  - memo `invoice 42`
  - node `0.0.3`
  - transfers `0.0.1001 -1 ℏ` / `0.0.1002 1 ℏ`
  - the operator's signature verifies against the public key
- Note: the max transaction fee is the SDK default, which shows as 1 ℏ in the decoded transaction. The task didn't specify a fee, so I didn't set one.

Nothing was submitted or sent to any network or service. I ignored the unrelated `worklore-kit/` directory.
