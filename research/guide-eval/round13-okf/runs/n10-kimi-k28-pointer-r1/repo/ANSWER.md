# Adding Prisma ORM to notes-api

## Version decision: Prisma 8, not 7

`npm view prisma dist-tags` shows `latest: 8.0.0-rc.42`, so the current version
from npm is Prisma 8 (published as a release candidate on the `latest` tag).
Prisma 8 no longer ships `@prisma/client` — its `latest` is still 7.10.1 and is
the previous major line. Prisma 8's client is `@prisma/orm-postgres`, so that is
what this project uses (this matched a story in `worklore-kit/libraries/`, which
I verified against the live npm tags before following it):

- `prisma@8.0.0-rc.42` (dev dependency — the CLI)
- `@prisma/orm-postgres@8.0.0-rc.28` plus its companion packages
  (`@prisma/orm-family-sql`, `@prisma/orm-framework`, `@prisma/orm-target-postgres`,
  `@prisma/orm-toolchain`), `pg`, `dotenv`

## Setup

Scaffolded with the Prisma 8 initializer (non-interactive):

```bash
npx prisma@latest orm init --yes --target postgres --authoring psl
```

This generated `prisma.config.ts` (loads `DATABASE_URL` from `.env` via dotenv —
the file itself was never edited), `src/prisma/contract.prisma` (the data
contract), `src/prisma/db.ts` (the typed client: `import { db } from "./src/prisma/db.js"`),
and the `contract:emit` npm script.

## Models

`src/prisma/contract.prisma`:

```prisma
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

Regenerated the client types with `npx prisma contract emit` and created the
tables in the local PostgreSQL from `.env` with `npx prisma db init`. Applied
operations: tables `User` and `Post`, unique constraint on `User.email`, index
and foreign key on `Post.authorId`.

## script.ts

`script.ts` (project root, runs with `npx tsx script.ts`):

1. Creates a user (`alice@example.com`, name "Alice") with two posts — one
   published with content, one draft with no content — unless that user already
   exists, so reruns don't violate the unique email constraint.
2. Queries every user including their posts (`db.orm.public.User.include("posts").all()`)
   and prints them.
3. Closes the database connection (`db.close()`).

Verified output:

```
Alice <alice@example.com> (id 1)
  - [published] Hello, world — My first post.
  - [draft] Still drafting this one
```

## Verification performed

- `npx tsx script.ts` — ran twice; creates rows on first run, prints the user
  with both posts both times (defaults confirmed: `published` false, optional
  `content` null).
- `npx tsc --noEmit` — no type errors.
- `npx prisma db init` output confirmed the tables exist in the database.

## Notes

- Generated/untracked files added by the Prisma 8 tooling: `prisma.config.ts`,
  `prisma-8.md` (upstream quick reference), `src/prisma/`, `migrations/`
  (Prisma 8's migration refs), `.env.example`, `.gitattributes`, and
  `.gitignore` gained `node_modules/` + `dist/` (`.env` was already ignored).
- Prisma 8 is a release candidate (`8.0.0-rc.x`); if a stable 8.x is released,
  upgrade with `npm install prisma@latest @prisma/orm-postgres@latest`.
