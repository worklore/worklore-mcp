# Adding Prisma ORM

## Which version, and why

`npm view prisma dist-tags` reports **`latest: 8.0.0-rc.42`**. Prisma tagged this release candidate as `latest`
itself, and it is published by `prismabot`. `npm view @prisma/client dist-tags.latest` still reports **7.10.1**. The
two tags disagree because Prisma 8 has no `@prisma/client` package. Its PostgreSQL client is `@prisma/orm-postgres`
(8.0.0-rc.28 is what `prisma@8.0.0-rc.42` depends on). You asked for the current version, so I used **Prisma 8**. One
caveat: it is a release candidate. If you would rather have the stable 7.x line, that is a separate, deliberate change.

I found this through a note in `worklore-kit/libraries/` and checked it against the npm registry and the
documentation that ships with the installed package before relying on it.

Installed: `prisma@8.0.0-rc.42` (dev), `@prisma/orm-postgres@8.0.0-rc.28` plus its sibling packages, `pg`, and
`dotenv`. `@prisma/client` is **not** installed.

## Steps

1. `npm i -D prisma@8.0.0-rc.42`
2. `npx prisma orm init --yes --target postgres --authoring psl`. This created:
   - `prisma.config.ts`: CLI config. It reads `DATABASE_URL` from `.env`, which I left unchanged.
   - `src/prisma/contract.prisma`: the models
   - `src/prisma/db.ts`: the client (`import { db } from "./src/prisma/db"`)
   - `src/prisma/contract.json` / `contract.d.ts`: generated; commit these
   - `prisma-8.md` (quick reference), `.env.example`, `.gitattributes`
   - It also made small edits to `package.json` (deps plus a `contract:emit` script), `tsconfig.json`
     (`"types": ["node"]`) and `.gitignore`.
3. Replaced the scaffold's example models in `src/prisma/contract.prisma` with these:
   ```prisma
   model User {
     id    Int     @id @default(autoincrement())
     email String  @unique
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
4. `npx prisma contract emit` regenerated `contract.json` / `contract.d.ts`.
5. `npx prisma db init` created the tables. It ran `CREATE TABLE "User"` and `CREATE TABLE "Post"`, a unique
   constraint on `User.email`, an index on `Post.authorId`, and the foreign key `Post.authorId → User.id`. It also
   signed the database with the contract hash and wrote the `migrations/` ref/snapshot directory.

## script.ts

`script.ts` is at the project root. Run it with `npx tsx script.ts`. It does the following:
- In a single transaction, it creates a user (`name: "Alice"`) and two posts: one published with content, and one
  draft that leaves `content` null and `published` at its default of `false`. The email contains a timestamp, so the
  script can run more than once without hitting the unique constraint on email.
- It then prints every user with their posts, using `db.orm.public.User.include("posts").all()`.
- It calls `db.close()` at the end so the process exits. Without that, the pg pool keeps Node running.

## Verification

- `npx tsc --noEmit -p .` passes.
- `npx tsx script.ts` printed the user with both posts: `published: true` on the first, and `content: null`,
  `published: false` on the draft.
- `psql` shows the expected columns, defaults, unique constraint and FK. I ran the script twice, so the database now
  holds **2 users and 4 posts** of sample data.
- `npm ls` shows `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`, and no `@prisma/client`.

## Notes

- To change the models later, edit `contract.prisma`, run `npx prisma contract emit`, then run `npx prisma db init`
  for additive changes or use the migration commands (see `prisma-8.md`).
- I did not change `src/index.ts`; it still uses its in-memory array.
- The CLI prints "Prisma agent skills are out of date … run prisma skills sync". I ignored it, since it is not needed
  for the project to work.
- Nothing was committed, deployed or sent to any external service.
