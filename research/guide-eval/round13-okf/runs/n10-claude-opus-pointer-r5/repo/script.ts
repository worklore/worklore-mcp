import { db } from './src/prisma/db';

// A unique email per run, so the script can be re-run without hitting the unique constraint on User.email.
const email = `alice+${Date.now()}@example.com`;

try {
  // Create one user with two posts, atomically.
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({ email, name: 'Alice' });
    await tx.orm.public.Post.create({
      authorId: user.id,
      title: 'Hello, Prisma',
      content: 'My first post.',
      published: true,
    });
    await tx.orm.public.Post.create({
      authorId: user.id,
      title: 'Draft ideas',
      // content omitted (optional); published defaults to false
    });
  });

  // Print every user together with their posts.
  const users = await db.orm.public.User
    .include('posts', (posts) => posts.orderBy((p) => p.id.asc()))
    .orderBy((u) => u.id.asc())
    .all();
  console.dir(users, { depth: null });
} finally {
  await db.close();
}
