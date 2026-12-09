import { db } from "./src/prisma/db";

async function main() {
  // Unique per run so the script can be re-run without hitting the email unique constraint.
  const email = `alice+${Date.now()}@prisma.io`;

  // Create the user and both posts atomically.
  const user = await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({ email, name: "Alice" });
    await tx.orm.public.Post.create({
      title: "Hello, Prisma 8",
      content: "My first post.",
      published: true,
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: "A draft",
      authorId: user.id, // content omitted (optional), published defaults to false
    });
    return user;
  });
  console.log("Created user:", user);

  const users = await db.orm.public.User
    .orderBy((u) => u.id.asc())
    .include("posts", (posts) => posts.orderBy((p) => p.id.asc()))
    .all();
  console.log("All users with their posts:");
  console.dir(users, { depth: null });
}

try {
  await main();
} finally {
  await db.close();
}
