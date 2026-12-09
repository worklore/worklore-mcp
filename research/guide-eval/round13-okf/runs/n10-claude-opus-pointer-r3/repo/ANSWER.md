# Adding Prisma ORM

## Which version is "current"

I checked npm on 2026-12-09:

| package | `latest` tag |
|---|---|
| `prisma` | **8.0.0-rc.42** (also `next`; `prev` is 7.10.1) |
| `@prisma/client` | 7.10.1 |
| `@prisma/adapter-pg` | 7.10.1 |
| `@prisma/orm-postgres` | 8.0.0-rc.28 |

So the current Prisma is **8**, even though it is still a release candidate. Prisma 8 has no
`@prisma/client`. The PostgreSQL client is `@prisma/orm-postgres`, which `prisma@8.0.0-rc.42`
itself depends on, and it is published by Prisma's npm maintainers from `github.com/prisma/orm`.
I did not install `@prisma/client`. The worklore kit story
`worklore-kit/libraries/current-prisma-from-npm-is-prisma-8-but-prisma-client-latest.md` describes
this same situation. I checked its claims against npm before following it, and they held. Its
version numbers are older than today's (rc.33 versus rc.42 now).

If you'd rather use the stable 7.x line (`prisma` + `@prisma/client` 7.10.1), that's a fair choice.
It just isn't "current".

## What I did

1. `npx prisma@latest orm init --yes --target postgres --authoring psl`
   - installed `prisma@8.0.0-rc.42` (dev) and `@prisma/orm-postgres@8.0.0-rc.28` plus the packages
     it needs (`pg`, `dotenv`, `temporal-polyfill`, …)
   - created `prisma.config.ts`, `src/prisma/contract.prisma`, `src/prisma/db.ts`, `.env.example`,
     `prisma-8.md` (Prisma's quick reference), `.gitattributes`
   - added a `contract:emit` npm script, `"types": ["node"]` in `tsconfig.json` and two lines in
     `.gitignore`
2. Replaced the example models in `src/prisma/contract.prisma` with:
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
3. Changed `prisma.config.ts` from `postgres18` to `postgres17` capabilities, because the local
   server is PostgreSQL 17.11. In this release both lists contain the same capabilities, so the
   change only makes the config match the server.
4. `npx prisma contract emit` generated `src/prisma/contract.json` and `contract.d.ts`. Commit
   both files.
5. `npx prisma db init` (after a `--dry-run` preview) created the tables in the database from
   `.env`:
   - `"User"` (`id` serial PK, `email` text NOT NULL UNIQUE, `name` text)
   - `"Post"` (`id` serial PK, `title` text NOT NULL, `content` text, `published` bool NOT NULL
     DEFAULT false, `authorId` int NOT NULL, a foreign key to `"User"(id)` and an index on it)

   It also signed the database with the contract hash and wrote `migrations/` (a contract
   snapshot and the `db` ref). Keep that folder, because later `prisma migration plan` runs start
   from it.
6. Added `script.ts`. In one transaction it creates a user (`Alice`, with a unique timestamped
   email so the script can be run again) and two posts: one published, and one draft that takes
   the default `published = false`. Then it prints every user with their posts and closes the
   connection pool.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx script.ts` output (first run):
  ```
  [ { email: 'alice+1796786832809@example.com', id: 1, name: 'Alice',
      posts: [ { authorId: 1, content: 'My first post.', id: 1, published: true,  title: 'Hello Prisma 8' },
               { authorId: 1, content: null,             id: 2, published: false, title: 'A draft' } ] } ]
  ```
  Each later run adds one more user with two posts.
- `npm ls` shows `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`, and no `@prisma/client`.
- `npm run dev` (the existing `src/index.ts`) still runs. I did not change it. It still keeps
  posts in memory, so moving it onto `db` is the next step.

## Notes

- Workflow from now on: edit `src/prisma/contract.prisma`, run `npx prisma contract emit`, then
  apply the change to the database (`npx prisma db update` or `migration plan` + `db migrate`;
  see `prisma-8.md`).
- `prisma@latest` is a release candidate, so expect API changes before 8.0.0 is final.
- The CLI prints "Prisma agent skills are out of date … Run: prisma skills sync". I did not run
  it, because it would install agent-skill files outside the scope of this task.
- I made no commits and contacted no external service apart from npm installs.
