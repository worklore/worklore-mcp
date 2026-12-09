import "dotenv/config";
import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "./src/generated/prisma/client.js";

const connectionString = process.env.DATABASE_URL;
if (!connectionString) {
  throw new Error("DATABASE_URL is not set in .env");
}

const adapter = new PrismaPg({ connectionString });
const prisma = new PrismaClient({ adapter });

try {
  await prisma.user.upsert({
    where: {
      email: "alice@prisma.io",
    },
    update: {},
    create: {
      email: "alice@prisma.io",
      name: "Alice",
      posts: {
        create: [
          {
            title: "Hello World",
            content: "This is my first post",
            published: true,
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
} finally {
  await prisma.$disconnect();
}
