import "dotenv/config"
import {
  AccountId,
  Hbar,
  PrivateKey,
  Timestamp,
  TransactionId,
  TransferTransaction,
} from "@hiero-ledger/sdk"

function requiredEnv(name: string): string {
  const value = process.env[name]
  if (value === undefined || value === "") {
    throw new Error(`missing required environment variable ${name}`)
  }
  return value
}

const operatorId = AccountId.fromString(requiredEnv("OPERATOR_ID"))
const operatorKey = PrivateKey.fromStringDer(requiredEnv("OPERATOR_KEY"))
const recipientId = AccountId.fromString(requiredEnv("RECIPIENT_ID"))
const validStartSeconds = Number.parseInt(requiredEnv("VALID_START"), 10)

const transaction = new TransferTransaction()
  .setTransactionId(
    TransactionId.withValidStart(operatorId, new Timestamp(validStartSeconds, 0)),
  )
  .setNodeAccountIds([AccountId.fromString("0.0.3")])
  .setTransactionMemo("invoice 42")
  .addHbarTransfer(operatorId, new Hbar(-1))
  .addHbarTransfer(recipientId, new Hbar(1))
  .freeze()

transaction.sign(operatorKey)

console.log(Buffer.from(transaction.toBytes()).toString("hex"))
