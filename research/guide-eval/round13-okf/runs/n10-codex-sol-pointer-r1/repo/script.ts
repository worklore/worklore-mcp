import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db';

async function main() {
  await db.transaction(async (tx) => {
    const user = await tx.orm.public.User.create({
      email: `alice-${randomUUID()}@example.com`,
      name: 'Alice',
    });

    await tx.orm.public.Post.create({
      title: 'My first post',
      content: 'Hello from Prisma!',
      authorId: user.id,
    });
    await tx.orm.public.Post.create({
      title: 'My second post',
      authorId: user.id,
    });
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(() => db.close());
