import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hashgraph/sdk";
import { config } from "dotenv";

config({ quiet: true });

function requiredEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"));
const validStart = Number(requiredEnv("VALID_START"));

if (!Number.isSafeInteger(validStart)) {
  throw new Error("VALID_START must be an integer number of Unix seconds");
}

const transaction = new TransferTransaction()
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(validStart, 0)),
  )
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .freeze();

await transaction.sign(operatorKey);
process.stdout.write(`${Buffer.from(transaction.toBytes()).toString("hex")}\n`);
