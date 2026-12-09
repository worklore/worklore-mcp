# Prisma ORM setup

Installed the current npm releases: `prisma@8.0.0-rc.42` (CLI) and
`@prisma/orm-postgres@8.0.0-rc.28` (PostgreSQL ORM), verified against npm's
`latest` tags. These are release candidates. Prisma 8 uses
`@prisma/orm-postgres`; `@prisma/client@latest` remains on the older 7.x line.
Dependencies are recorded in `package.json` and `package-lock.json`.

Configured Prisma in `prisma.config.ts` to load the existing `DATABASE_URL`
from `.env`, with capabilities matching the local PostgreSQL 17 server.
Added the reusable database client in `src/prisma/db.ts`.

Defined `src/prisma/contract.prisma` with:

- `User`: auto-incrementing primary key, unique required email, optional name,
  and a collection of posts.
- `Post`: auto-incrementing primary key, required title, optional content,
  required published flag defaulting to false, and a required author foreign key.

Ran `npx prisma contract emit` to generate `contract.json` and `contract.d.ts`,
then `npx prisma db init` to create the tables, email uniqueness constraint,
foreign key, and author index in the local database. Retained the generated
database reference and contract snapshot under `migrations/`. This bootstrap
uses `db init`; it does not create a migration history entry.

Added root `script.ts`. It creates a user and two posts in one transaction,
then prints every user including their posts as formatted JSON. A UUID in the
sample email allows repeated runs to create a fresh user without violating
email uniqueness. The script closes the database connection in `finally` and
sets a failing exit code on errors.

Run it with:

```sh
npx tsx script.ts
```

Verified:

- `npx tsc --noEmit` passed.
- `npx tsx script.ts` passed and left one sample user with two posts in the database.
- Output included both posts with `published: false`, and omitted content became `null`.
- PostgreSQL catalog queries confirmed column nullability, the false default,
  primary keys, unique email constraint, and required author foreign key.
- `npm ls prisma @prisma/orm-postgres @prisma/client` confirmed the installed versions
  and that the legacy client is absent.

All project changes are inside this directory; the only database changed was
local PostgreSQL from `.env`. Nothing was deployed, published, or submitted.
