import dotenv from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";
import { TREASURY_MEMO_PREFIX } from "./index.ts";

dotenv.config({ quiet: true });

function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

async function main(): Promise<void> {
  const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
  const operatorKey = PrivateKey.fromStringDer(requireEnv("OPERATOR_KEY"));
  const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));
  const validStartSeconds = Number(requireEnv("VALID_START"));

  if (!Number.isInteger(validStartSeconds) || validStartSeconds < 0) {
    throw new Error(`Invalid VALID_START Unix timestamp: ${process.env.VALID_START}`);
  }

  const transactionId = TransactionId.withValidStart(
    operatorId,
    new Timestamp(validStartSeconds, 0),
  );

  const transaction = new TransferTransaction()
    .addHbarTransfer(operatorId, new Hbar(-1))
    .addHbarTransfer(recipientId, new Hbar(1))
    .setTransactionMemo(`${TREASURY_MEMO_PREFIX} 42`)
    .setNodeAccountIds([AccountId.fromString("0.0.3")])
    .setTransactionId(transactionId)
    .freeze();

  const signedTransaction = await transaction.sign(operatorKey);
  const signedBytes = signedTransaction.toBytes();

  console.log(Buffer.from(signedBytes).toString("hex"));
}

await main();
