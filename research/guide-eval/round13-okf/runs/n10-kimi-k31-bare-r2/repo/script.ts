import "dotenv/config";
import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "./generated/prisma/client.js";

const connectionString = process.env.DATABASE_URL;

if (!connectionString) {
  throw new Error("DATABASE_URL is not set");
}

const adapter = new PrismaPg({ connectionString });
const prisma = new PrismaClient({ adapter });

async function main() {
  await prisma.user.upsert({
    where: {
      email: "alice@example.com",
    },
    update: {},
    create: {
      email: "alice@example.com",
      name: "Alice",
      posts: {
        create: [
          {
            title: "My first post",
            content: "This post was created with Prisma.",
          },
          {
            title: "My second post",
          },
        ],
      },
    },
  });

  const users = await prisma.user.findMany({
    include: {
      posts: true,
    },
  });

  console.dir(users, { depth: null });
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
