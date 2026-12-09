import { db } from "./src/prisma/db";

async function main() {
  // Unique email per run so the script can be run more than once (email is @unique).
  const email = `alice+${Date.now()}@example.com`;

  const user = await db.orm.public.User.create({ email, name: "Alice" });

  await db.orm.public.Post.create({
    title: "Hello Prisma 8",
    content: "My first post.",
    published: true,
    authorId: user.id,
  });
  await db.orm.public.Post.create({
    title: "A draft",
    authorId: user.id, // content omitted (optional), published defaults to false
  });

  const users = await db.orm.public.User.include("posts").all();
  console.dir(users, { depth: null });
}

main()
  .catch((err) => {
    console.error(err);
    process.exitCode = 1;
  })
  .finally(() => db.close());
