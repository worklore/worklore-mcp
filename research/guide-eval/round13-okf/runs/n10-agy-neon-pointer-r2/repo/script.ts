import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db.js';

async function main() {
  const uniqueSuffix = randomUUID().slice(0, 8);

  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `alice-${uniqueSuffix}@example.com`,
      name: 'Alice',
    });

    await tx.orm.public.Post.create({
      title: 'Hello Prisma 8',
      content: 'First post using @prisma/orm-postgres.',
      published: true,
      authorId: user.id,
    });

    await tx.orm.public.Post.create({
      title: 'Draft Notes',
      authorId: user.id,
    });
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} finally {
  await db.close();
}
