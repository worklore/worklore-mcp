import { config as loadEnv } from "dotenv";
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk";

loadEnv({ quiet: true });

function requireEnv(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

async function main(): Promise<void> {
  const operatorId = AccountId.fromString(requireEnv("OPERATOR_ID"));
  const operatorKey = PrivateKey.fromStringDer(requireEnv("OPERATOR_KEY"));
  const recipientId = AccountId.fromString(requireEnv("RECIPIENT_ID"));
  const validStartRaw = requireEnv("VALID_START");

  if (!/^\d+$/.test(validStartRaw)) {
    throw new Error(`VALID_START must be a Unix timestamp in seconds, got: ${validStartRaw}`);
  }
  const validStartSeconds = Number(validStartRaw);
  if (!Number.isSafeInteger(validStartSeconds)) {
    throw new Error(`VALID_START is out of safe integer range: ${validStartRaw}`);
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

  const signedTransaction = await transaction.sign(operatorKey);
  const bytes = signedTransaction.toBytes();

  process.stdout.write(`${Buffer.from(bytes).toString("hex")}\n`);
}

await main();
