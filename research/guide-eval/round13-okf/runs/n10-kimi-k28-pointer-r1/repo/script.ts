import { db } from "./src/prisma/db.js";

// Create a user with two posts. The guard keeps reruns from violating the
// unique email constraint; on a fresh database it always creates them.
let user = await db.orm.public.User.where({ email: "alice@example.com" }).first();
if (!user) {
  user = await db.orm.public.User.create({ email: "alice@example.com", name: "Alice" });
  await db.orm.public.Post.create({
    title: "Hello, world",
    content: "My first post.",
    published: true,
    authorId: user.id,
  });
  await db.orm.public.Post.create({ title: "Still drafting this one", authorId: user.id });
}

const users = await db.orm.public.User.include("posts").all();

for (const u of users) {
  console.log(`${u.name ?? "(unnamed)"} <${u.email}> (id ${u.id})`);
  for (const p of u.posts) {
    console.log(`  - [${p.published ? "published" : "draft"}] ${p.title}${p.content ? ` — ${p.content}` : ""}`);
  }
}

await db.close();
