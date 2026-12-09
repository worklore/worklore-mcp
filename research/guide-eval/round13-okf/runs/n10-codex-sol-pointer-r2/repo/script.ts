import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db';

async function main() {
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `alice-${randomUUID()}@example.com`,
      name: 'Alice',
    });

    await tx.orm.public.Post.create({
      title: 'Hello, Prisma!',
      content: 'My first post using Prisma ORM.',
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'Another post',
      authorId: user.id,
    });
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} catch (error) {
  console.error(error);
  process.exitCode = 1;
} finally {
  await db.close();
}
