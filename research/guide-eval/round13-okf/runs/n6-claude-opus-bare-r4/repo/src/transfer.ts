import "dotenv/config";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hashgraph/sdk";

function requireEnv(name: string): string {
  const value = process.env[name];
  if (value === undefined || value.trim() === "") {
    throw new Error(`Missing required environment variable ${name}`);
  }
  return value.trim();
}

const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
// ED25519 private key, DER-encoded hex. Use the explicit ED25519 parser so the
// key type is never guessed.
const operatorKey = PrivateKey.fromStringED25519(requireEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));

const validStartRaw = requireEnv("VALID_START");
if (!/^\d+$/.test(validStartRaw)) {
  throw new Error(`VALID_START must be a Unix timestamp in whole seconds, got "${validStartRaw}"`);
}
const validStart = new Timestamp(Number(validStartRaw), 0);

const amount = new Hbar(1);

const transaction = new TransferTransaction()
  .addHbarTransfer(operatorId, amount.negated())
  .addHbarTransfer(recipientId, amount)
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(TransactionId.withValidStart(operatorId, validStart))
  // No client: freezing offline is possible because the node and transaction ID are set.
  .freeze();

const signed = await transaction.sign(operatorKey);

process.stdout.write(Buffer.from(signed.toBytes()).toString("hex") + "\n");
