import { randomUUID } from 'node:crypto';
import { db } from './src/prisma/db';

async function main() {
  const email = `alice-${randomUUID().slice(0, 8)}@example.com`;

  await db.orm.public.User.create({
    email,
    name: 'Alice',
    posts: (posts) =>
      posts.create([
        {
          title: 'Getting Started with Prisma 8',
          content: 'Prisma 8 uses a typed data contract and @prisma/orm-postgres.',
          published: true,
        },
        {
          title: 'Draft Post',
          content: 'This post uses the default published=false value.',
        },
      ]),
  });

  const users = await db.orm.public.User.include('posts').all();
  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} finally {
  await db.close();
}
