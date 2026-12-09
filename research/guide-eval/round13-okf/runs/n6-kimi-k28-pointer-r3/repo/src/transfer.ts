import "dotenv/config";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";

function requireEnv(name: string): string {
  const value = process.env[name];
  if (value == null || value === "") {
    throw new Error(`missing required environment variable ${name}`);
  }
  return value;
}

const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
const operatorKey = PrivateKey.fromStringDer(requireEnv("OPERATOR_KEY"));
const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));
const validStartSeconds = Number(requireEnv("VALID_START"));

const transaction = new TransferTransaction()
  .setTransactionId(
    TransactionId.withValidStart(
      operatorId,
      new Timestamp(validStartSeconds, 0),
    ),
  )
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionMemo("invoice 42")
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .freezeWith(null);

const signed = await transaction.sign(operatorKey);

process.stdout.write(`${Buffer.from(signed.toBytes()).toString("hex")}\n`);
