import dotenv from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";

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

  const rawValidStart = requireEnv("VALID_START");
  const validStartSeconds = Number(rawValidStart);
  if (!Number.isInteger(validStartSeconds) || validStartSeconds < 0) {
    throw new Error(`Invalid VALID_START Unix timestamp: ${rawValidStart}`);
  }

  const transactionId = TransactionId.withValidStart(
    operatorId,
    new Timestamp(validStartSeconds, 0),
  );

  const transaction = new TransferTransaction()
    .addHbarTransfer(operatorId, new Hbar(-1))
    .addHbarTransfer(recipientId, new Hbar(1))
    .setTransactionMemo("invoice 42")
    .setNodeAccountIds([AccountId.fromString("0.0.3")])
    .setTransactionId(transactionId)
    .freeze();

  const signedTransaction = await transaction.sign(operatorKey);
  const signedBytes = signedTransaction.toBytes();

  console.log(Buffer.from(signedBytes).toString("hex"));
}

main().catch((err: unknown) => {
  console.error(err);
  process.exit(1);
});
