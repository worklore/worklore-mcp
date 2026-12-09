# What I did

## SDK package: `@hiero-ledger/sdk` 2.91.0 (not `@hashgraph/sdk`)

The Hedera JavaScript SDK has moved to the Hiero name. On npm (checked 2026-12-08):

| package | latest | last publish |
|---|---|---|
| `@hashgraph/sdk` | 2.81.0 | 2026-03-13 |
| `@hiero-ledger/sdk` | 2.91.0 | 2026-11-09 |

`@hashgraph/sdk` is still tagged `latest` and isn't marked deprecated, so `npm view` on it
makes it look current, but it stopped getting releases in March 2026. Both packages
point at the same repo, `github.com/hiero-ledger/hiero-sdk-js`. The `@hiero-ledger/sdk`
maintainers include Swirlds Labs/Hashgraph engineers (one also maintains `@hashgraph/sdk`)
and LF Decentralized Trust. I found this through the project's worklore kit story
`worklore-kit/libraries/the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d.md`
and checked it against the registry myself. The project had no Hedera SDK before, so
there was nothing to migrate.

`npm install @hiero-ledger/sdk` → `"@hiero-ledger/sdk": "^2.91.0"` in package.json,
plus package-lock.json. I added a `.gitignore` for `node_modules/`.

## `src/transfer.ts`

- Loads `.env` with `dotenv` using `config({ quiet: true })`. dotenv 17 otherwise prints
  an "injecting env" line to stdout, and stdout must contain only the hex.
- Checks that each variable is present and that VALID_START is an integer of seconds.
- `TransferTransaction`: −1 ℏ from OPERATOR_ID, +1 ℏ to RECIPIENT_ID, memo `invoice 42`
  (built from the existing `TREASURY_MEMO_PREFIX` in `src/index.ts`), node `0.0.3`, and
  transaction ID `TransactionId.withValidStart(operator, new Timestamp(VALID_START, 0))`.
- `freeze()` without a `Client` (it works because the node and transaction ID are set
  explicitly), then `sign(PrivateKey.fromStringDer(OPERATOR_KEY))`, then prints
  `toBytes()` as hex followed by one newline.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx src/transfer.ts` prints one hex line. It is deterministic because ED25519
  signatures are deterministic.
- I decoded the output with `Transaction.fromBytes` (in a throwaway script outside the
  repo): ID `0.0.1001@1793000000.000000000`, node `[0.0.3]`, memo `"invoice 42"`,
  transfers `0.0.1001: -100000000 tinybar` and `0.0.1002: +100000000 tinybar`, and
  `publicKey.verifyTransaction(...)` returns `true`.
- I ran it under macOS `sandbox-exec` with outbound network denied. The output was
  byte-for-byte the same, so it works offline. Nothing was submitted anywhere.

## Notes

- npm's `allowScripts` held back the postinstall scripts of `protobufjs` and `esbuild`.
  Everything above works without them, so I didn't approve them.
- If there are other services in this setup, check them for `@hashgraph/sdk` too.
