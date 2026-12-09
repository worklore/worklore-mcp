# Prisma ORM setup

I added the current Prisma 8 packages from npm and connected them to the local PostgreSQL database through the existing `DATABASE_URL` in `.env`.

At setup time, npm's `latest` tag pointed to `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`. Prisma 8 uses `@prisma/orm-postgres`; the older `@prisma/client` package was not installed.

## Changes

- Initialized Prisma's PostgreSQL integration, adding the required dependencies, `prisma.config.ts`, and the database client in `src/prisma/db.ts`.
- Defined the models in `src/prisma/contract.prisma`:
  - `User`: auto-incrementing ID, unique required email, optional name, and related posts.
  - `Post`: auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author relation through `authorId`.
- Generated `src/prisma/contract.json` and `src/prisma/contract.d.ts` with `npx prisma contract emit`.
- Created the database tables, unique email constraint, author foreign key, and author index with `npx prisma db init`.
- Added root `script.ts`, which creates Alice with two posts, queries every user with their posts included, prints the result as JSON, and closes the database connection. On subsequent runs it reuses Alice instead of violating the unique email constraint or adding duplicate posts.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx script.ts` runs successfully and prints Alice with both posts. The first post has `published: false` from the database default, and the second has `published: true`.

To regenerate the contract after changing the models, run:

```sh
npx prisma contract emit
```
