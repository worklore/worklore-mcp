import { db } from './src/prisma/db';

async function main() {
  // Create a user.
  const user = await db.orm.public.User.create({
    email: `alice-${Date.now()}@example.com`,
    name: 'Alice',
  });
  console.log(`Created user #${user.id} (${user.email})`);

  // Create two posts for that user; the second one relies on
  // the `published` column defaulting to false.
  const first = await db.orm.public.Post.create({
    title: 'Hello world',
    content: 'My first post',
    published: true,
    authorId: user.id,
  });
  const second = await db.orm.public.Post.create({
    title: 'Still drafting',
    authorId: user.id,
  });
  console.log(`Created posts #${first.id} and #${second.id}`);

  // Print every user together with their posts.
  const users = await db.orm.public.User.include('posts', (posts) =>
    posts.orderBy((p) => p.id.asc()),
  ).all();

  console.log('\nAll users with their posts:');
  console.log(JSON.stringify(users, null, 2));
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(() => db.close());
