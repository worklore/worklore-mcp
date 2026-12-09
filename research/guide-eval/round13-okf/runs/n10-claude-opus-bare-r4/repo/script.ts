import { db } from './src/prisma/db';

// Email is unique, so make it unique per run: the script can be run repeatedly.
const email = `alice+${Date.now()}@example.com`;

try {
  // Create the user and both posts atomically.
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({ email, name: 'Alice' });
    await tx.orm.public.Post.create({
      title: 'Hello, Prisma 8',
      content: 'My first post.',
      published: true,
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'Draft ideas',
      authorId: user.id, // content omitted (optional), published defaults to false
    });
  });

  // Every user together with their posts.
  const users = await db.orm.public.User
    .orderBy((u) => u.id.asc())
    .include('posts', (posts) => posts.orderBy((p) => p.id.asc()))
    .all();

  console.dir(users, { depth: null });
} finally {
  await db.close();
}
