# What was done

## Prisma installation

Installed the current Prisma from npm (its `latest` dist-tag): the `prisma` CLI
`8.0.0-rc.42` as a dev dependency, plus Prisma 8's Postgres ORM runtime packages
(`@prisma/orm-postgres` and its `@prisma/orm-*` peers, `8.0.0-rc.28`), `pg`,
`dotenv`, and `temporal-polyfill`. Prisma 8 was set up with:

```
npx prisma orm init --target postgres --authoring psl
```

which scaffolded `prisma.config.ts` (loads `.env`, connects with
`DATABASE_URL`), `src/prisma/db.ts` (the typed client), `prisma-8.md`, and
`.env.example`. The existing `.env` (local PostgreSQL) was left untouched and
is read via `import 'dotenv/config'`.

## Data model

`src/prisma/contract.prisma` (the Prisma 8 "contract", i.e. the schema):

```prisma
// use prisma-8

model User {
  id    Int    @id @default(autoincrement())
  email String @unique
  name  String?
  posts Post[]
}

model Post {
  id        Int     @id @default(autoincrement())
  title     String
  content   String?
  published Boolean @default(false)
  author    User    @relation(fields: [authorId], references: [id])
  authorId  Int
}
```

Then `npx prisma contract emit` generated `src/prisma/contract.json` and
`src/prisma/contract.d.ts` (the typed client artifacts).

## Creating the tables

```
npx prisma db init
```

Created the tables in the `.env` database and signed it with the contract:
`"User"` (with unique constraint on `email`), `"Post"` (with index and foreign
key `authorId → User.id`), plus a `migrations/` directory recording the
contract snapshot and db ref.

## script.ts

`script.ts` (project root) imports the client from `src/prisma/db.ts`, then:

1. Creates a user (unique email with a timestamp so re-runs don't collide on
   the unique constraint, optional `name` set to `Alice`).
2. Creates two posts for that user — the first `published: true` with content,
   the second relying on the `published` column default (`false`) and leaving
   `content` null.
3. Prints every user in the database together with their posts
   (`db.orm.public.User.include('posts', ...).all()`), then closes the pool
   with `await db.close()` so the process exits.

Run it with:

```
npx tsx script.ts
```

Verified end-to-end (three runs; `npx tsc --noEmit` is clean). Output shows
each user with both posts, e.g.:

```
Created user #1 (alice-1796822379333@example.com)
Created posts #1 and #2

All users with their posts:
[
  {
    "email": "alice-1796822379333@example.com",
    "id": 1,
    "name": "Alice",
    "posts": [
      { "authorId": 1, "content": "My first post", "id": 1, "published": true, "title": "Hello world" },
      { "authorId": 1, "content": null, "id": 2, "published": false, "title": "Still drafting" }
    ]
  }
]
```

## Notes

- The `.env` file was never read or modified; the CLI and the client load
  `DATABASE_URL` from it themselves.
- Because the email is timestamped, every run adds one more user with two
  posts, and the final listing prints all of them — useful for seeing the
  "every user with their posts" query aggregate data.
- The scaffold's starter schema (`username`, `temporal.UpdatedAt` fields) was
  replaced with exactly the requested models.
- One Prisma-vs-server version note: the v8 config requires PostgreSQL ≥ 15;
  the local server accepted all declared capabilities, so no config change
  was needed.
