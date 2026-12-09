import dotenv from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hashgraph/sdk";

dotenv.config({ quiet: true });

function requiredEnv(name: string): string {
  const value = process.env[name];
  if (value === undefined || value === "") {
    throw new Error(`${name} is required`);
  }
  return value;
}

const validStartText = requiredEnv("VALID_START");
const validStart = Number(validStartText);
if (!/^\d+$/.test(validStartText) || !Number.isSafeInteger(validStart)) {
  throw new Error("VALID_START must be a non-negative integer in Unix seconds");
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"));
const oneHbar = new Hbar(1);

const transaction = new TransferTransaction()
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(validStart, 0)),
  )
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionMemo("invoice 42")
  .addHbarTransfer(operatorId, oneHbar.negated())
  .addHbarTransfer(recipientId, oneHbar)
  .freeze();

await transaction.sign(operatorKey);
console.log(Buffer.from(transaction.toBytes()).toString("hex"));
