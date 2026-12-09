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
    throw new Error(`${name} is required`);
  }
  return value;
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"));
const validStartSeconds = Number(requiredEnv("VALID_START"));

if (!Number.isSafeInteger(validStartSeconds)) {
  throw new Error("VALID_START must be an integer number of Unix seconds");
}

const transaction = new TransferTransaction()
  .setTransactionId(
    TransactionId.withValidStart(
      operatorId,
      new Timestamp(validStartSeconds, 0),
    ),
  )
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .setTransactionMemo("invoice 42")
  .freeze();

const signedTransaction = await transaction.sign(operatorKey);

console.log(Buffer.from(signedTransaction.toBytes()).toString("hex"));
