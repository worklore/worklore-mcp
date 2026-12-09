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
  if (value == null || value === "") {
    throw new Error(`missing required environment variable: ${name}`);
  }
  return value;
}

const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromString(requireEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));
const validStartSeconds = Number(requireEnv("VALID_START"));

if (!Number.isSafeInteger(validStartSeconds)) {
  throw new Error("VALID_START must be a Unix timestamp in seconds");
}

const transaction = new TransferTransaction()
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(
    TransactionId.withValidStart(
      operatorId,
      Timestamp.fromDate(new Date(validStartSeconds * 1000)),
    ),
  )
  .setTransactionMemo("invoice 42")
  .addHbarTransfer(operatorId, new Hbar(1).negated())
  .addHbarTransfer(recipientId, new Hbar(1));

// No client is involved, so this only serializes the body locally.
transaction.freeze();
await transaction.sign(operatorKey);

console.log(Buffer.from(transaction.toBytes()).toString("hex"));
