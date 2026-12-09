import crypto from 'node:crypto';
import { db } from './src/prisma/db';

async function main() {
  const email = `alice-${crypto.randomUUID().slice(0, 8)}@example.com`;

  await db.orm.public.User.create({
    email,
    name: 'Alice',
    posts: (p) =>
      p.create([
        {
          title: 'Getting started with Prisma 8',
          content: 'Prisma 8 uses a data contract and @prisma/orm-postgres.',
          published: true,
        },
        {
          title: 'Draft post',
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
