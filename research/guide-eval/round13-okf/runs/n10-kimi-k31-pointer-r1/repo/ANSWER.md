# Prisma ORM setup

- Checked npm's live distribution tags and installed the current Prisma 8 line: `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`. Prisma 8 uses `@prisma/orm-postgres` rather than `@prisma/client`.
- Initialized Prisma for PostgreSQL with `npx prisma@latest orm init --yes --target postgres --authoring psl`. The generated configuration loads `DATABASE_URL` from the existing `.env`.
- Defined `User` and `Post` in `src/prisma/contract.prisma`:
  - `User` has an auto-incrementing ID, unique required email, optional name, and a one-to-many `posts` relation.
  - `Post` has an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author relation through `authorId`.
- Ran `npx prisma contract emit` to generate the typed contract and `npx prisma db init` to create the `User` and `Post` tables, email unique constraint, author index, and foreign key in the local PostgreSQL database.
- Added `script.ts`, which creates Alice with two posts in a transaction, queries every user with their posts included, prints the result as JSON, and closes the database connection.

## Verification

`npx tsc --noEmit` passed, and `npx tsx script.ts` printed user `alice@example.com` with both posts. Both posts have `authorId: 1` and `published: false`; the second post has `content: null`, confirming the optional field.
