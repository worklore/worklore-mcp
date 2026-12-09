import "dotenv/config";
import { PrismaClient } from "./src/generated/prisma/client.js";
import { PrismaPg } from "@prisma/adapter-pg";

const prisma = new PrismaClient({
  adapter: new PrismaPg({ connectionString: process.env.DATABASE_URL }),
});

async function main() {
  const user = await prisma.user.create({
    data: {
      email: "alice@example.com",
      name: "Alice",
      posts: {
        create: [
          { title: "Hello world", content: "My first post", published: true },
          { title: "Draft: second post" },
        ],
      },
    },
  });
  console.log(`Created user ${user.email} (id ${user.id}) with 2 posts`);

  const users = await prisma.user.findMany({
    include: { posts: true },
    orderBy: { id: "asc" },
  });

  console.log("\nAll users with their posts:");
  for (const u of users) {
    console.log(`- ${u.email} (name: ${u.name ?? "none"})`);
    for (const post of u.posts) {
      console.log(
        `    [${post.published ? "published" : "draft"}] ${post.title}` +
          (post.content ? ` — ${post.content}` : "")
      );
    }
  }
}

main()
  .catch((err) => {
    console.error(err);
    process.exit(1);
  })
  .finally(() => prisma.$disconnect());
