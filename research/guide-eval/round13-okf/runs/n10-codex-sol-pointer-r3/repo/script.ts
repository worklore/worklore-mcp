import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db';

try {
  // Keep the user and both posts together if any insert fails.
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `alice-${randomUUID()}@example.com`,
      name: 'Alice',
    });

    await tx.orm.public.Post.create({
      title: 'Hello, Prisma!',
      content: 'My first post using PostgreSQL.',
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'A second post',
      authorId: user.id,
    });
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
} catch (error) {
  console.error(error);
  process.exitCode = 1;
} finally {
  await db.close();
}
