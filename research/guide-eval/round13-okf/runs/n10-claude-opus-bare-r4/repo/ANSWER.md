# Prisma ORM added: what I did

## Which version is "current"

On npm today, `npm view prisma dist-tags` has **`latest: 8.0.0-rc.42`**. Prisma itself put the Prisma 8 release candidate on `latest`.
`@prisma/client@latest` is still **7.10.1**. Prisma 8 doesn't use `@prisma/client`. Its PostgreSQL client is
`@prisma/orm-postgres`, a direct dependency of `prisma@8.0.0-rc.42`, published by Prisma's npm maintainers.
(Its own `latest` tag is `8.0.0-rc.28`, which is the exact version the CLI depends on.)

So the project uses **Prisma 8**, which is what npm currently ships:

| package | version |
|---|---|
| `prisma` (dev, CLI) | 8.0.0-rc.42 |
| `@prisma/orm-postgres` (+ its `orm-*` siblings) | 8.0.0-rc.28 |
| `@prisma/client` | not installed (not part of Prisma 8) |

Caveat: this is a **release candidate**. If you'd rather use the stable line, Prisma 7.10.1 (`prisma@prev` + `@prisma/client`)
is the alternative, but it's a major version behind. (`worklore-kit/libraries/` in this repo has a note describing the same
npm-tag split. I checked its claims against npm and the installed packages before using it.)

## Steps

1. `npm install -D prisma@8.0.0-rc.42`
2. `npx prisma orm init --yes --target postgres --authoring psl`. This scaffolded `prisma.config.ts`,
   `src/prisma/contract.prisma`, `src/prisma/db.ts`, `prisma-8.md` (quick reference), `.env.example` and `.gitattributes`. It
   installed `@prisma/orm-postgres`, `pg`, `dotenv`, etc., added `"types": ["node"]` to `tsconfig.json`, an npm
   script `contract:emit`, and two lines in `.gitignore`. It left `.env` alone.
3. Replaced the scaffold's example models in **`src/prisma/contract.prisma`** with the requested ones:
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
4. `npx prisma contract emit` generated `src/prisma/contract.json` and `contract.d.ts`.
5. `npx prisma db init --dry-run`, then `npx prisma db init`. This created the tables in the database from `.env`
   (PostgreSQL 17.11, previously empty):
   - `public."User"`: `id serial PK`, `email text NOT NULL UNIQUE`, `name text NULL`
   - `public."Post"`: `id serial PK`, `title text NOT NULL`, `content text NULL`,
     `published bool NOT NULL DEFAULT false`, `authorId int4 NOT NULL` FK → `User(id)` (indexed)
   - Prisma 8 also creates its own bookkeeping schema, `prisma` (tables `config`, `contract`, `ledger`, `signatures`), and writes
     `migrations/app/refs/db.json` plus `migrations/snapshots/` locally.
6. Added **`script.ts`** at the root. In one transaction it creates a user with two posts: one published with content,
   and one with no content, so `published` falls back to its default of `false`. It then prints every user with their posts
   (`db.orm.public.User.include('posts')`) and closes the pool so the process exits. The email gets a timestamp
   (`alice+<ms>@example.com`) so the script can be re-run without breaking the unique constraint.

## Verification

- `npx tsx script.ts` runs. Output of the first run:
  ```
  [ { email: 'alice+1796787875045@example.com', id: 1, name: 'Alice',
      posts: [ { authorId: 1, content: 'My first post.', id: 1, published: true,  title: 'Hello, Prisma 8' },
               { authorId: 1, content: null,             id: 2, published: false, title: 'Draft ideas' } ] } ]
  ```
- `npx tsc --noEmit` passes.
- `psql`: `User` has 1 row and `Post` has 2. Each run of the script adds one more user and two more posts.

## Notes

- **CLI telemetry.** The Prisma 8 CLI sends anonymous usage telemetry by default. I noticed this after my first few
  `prisma --help` / `prisma telemetry status` calls, so those may have sent events before I opted out. Every command after that ran with
  `DO_NOT_TRACK=1 PRISMA_DISABLE_TELEMETRY=1`. I used env vars rather than `prisma telemetry disable`
  because that command writes to `~/.config/prisma`, outside this directory. To turn it off permanently, run
  `npx prisma telemetry disable` or export those variables in your shell. The runtime library used by
  `script.ts` contains no telemetry endpoint.
- The CLI prints "Prisma agent skills are out of date … Run: prisma skills sync" on every command. I didn't run it, since
  it isn't needed for this task.
- When you change the models: edit `src/prisma/contract.prisma`, run `npx prisma contract emit`, then use `npx prisma migration …`
  (see `prisma-8.md`).
- I didn't change `src/index.ts`, which still uses its in-memory store. Nothing was committed, deployed or published.
