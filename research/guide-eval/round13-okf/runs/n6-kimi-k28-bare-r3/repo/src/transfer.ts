import "dotenv/config";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hashgraph/sdk";

function requiredEnv(name: string): string {
  const value = process.env[name];
  if (value === undefined || value === "") {
    throw new Error(`missing required environment variable: ${name}`);
  }
  return value;
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"));

const validStartSeconds = Number(requiredEnv("VALID_START"));
if (!Number.isInteger(validStartSeconds) || validStartSeconds < 0) {
  throw new Error("VALID_START must be a non-negative integer of Unix seconds");
}

const transaction = new TransferTransaction()
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0)),
  )
  .freeze();

await transaction.sign(operatorKey);

process.stdout.write(Buffer.from(transaction.toBytes()).toString("hex") + "\n");
