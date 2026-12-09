import crypto from 'node:crypto';
import { db } from './src/prisma/db';

async function main() {
  const uniqueSuffix = crypto.randomUUID().slice(0, 8);
  const createdUser = await db.orm.public.User.create({
    email: `alice-${uniqueSuffix}@example.com`,
    name: 'Alice',
    posts: (p) =>
      p.create([
        {
          title: 'Getting Started with Prisma 8',
          content: 'Exploring the contract-first PostgreSQL ORM.',
          published: true,
        },
        {
          title: 'Draft Notes',
        },
      ]),
  });

  console.log('Created user:', createdUser);

  const users = await db.orm.public.User.include('posts').all();
  console.log('All users with posts:');
  console.log(JSON.stringify(users, null, 2));
}

try {
  await main();
} finally {
  await db.close();
}
