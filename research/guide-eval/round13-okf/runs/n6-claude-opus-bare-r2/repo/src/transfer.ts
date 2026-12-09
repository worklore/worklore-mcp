import { config } from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";

// quiet: dotenv 17 otherwise logs a banner to stdout, which would corrupt the output.
config({ quiet: true });

function requireEnv(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) {
    throw new Error(`Missing required environment variable ${name}`);
  }
  return value;
}

const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));

// Parse the key explicitly as DER so the SDK does not have to guess the key type.
const operatorKey = PrivateKey.fromStringDer(requireEnv("OPERATOR_KEY"));
if (operatorKey.type !== "ED25519") {
  throw new Error(`OPERATOR_KEY must be an ED25519 key, got ${operatorKey.type}`);
}

const validStartRaw = requireEnv("VALID_START");
if (!/^\d+$/.test(validStartRaw)) {
  throw new Error(`VALID_START must be whole Unix seconds, got "${validStartRaw}"`);
}
const validStart = new Timestamp(Number(validStartRaw), 0);

const amount = new Hbar(1);

const transaction = new TransferTransaction()
  .addHbarTransfer(operatorId, amount.negated())
  .addHbarTransfer(recipientId, amount)
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(TransactionId.withValidStart(operatorId, validStart))
  // No client: freezing works offline because node and transaction ID are set.
  .freeze();

const signed = await transaction.sign(operatorKey);

process.stdout.write(Buffer.from(signed.toBytes()).toString("hex") + "\n");
