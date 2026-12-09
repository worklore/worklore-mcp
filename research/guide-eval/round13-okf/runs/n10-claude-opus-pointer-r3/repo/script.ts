import { db } from './src/prisma/db';

// A unique email per run, so the script can be re-run without hitting the unique constraint.
const email = `alice+${Date.now()}@example.com`;

try {
  // Create one user and two posts atomically.
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({ email, name: 'Alice' });
    await tx.orm.public.Post.create({
      title: 'Hello Prisma 8',
      content: 'My first post.',
      published: true,
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'A draft',
      authorId: user.id,
    });
  });

  // Print every user together with their posts.
  const users = await db.orm.public.User.orderBy((u) => u.id.asc())
    .include('posts', (posts) => posts.orderBy((p) => p.id.asc()))
    .all();
  console.dir(users, { depth: null });
} finally {
  await db.close();
}
